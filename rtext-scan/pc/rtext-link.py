#!/usr/bin/env python3
"""RText Link: shares the text you copy on this PC with a PS Vita, and the other way round.
It also reads the text of the screenshots and photos that the console sends. Python 3 and Tkinter; for the reading,
rtext-ocr beside this file or Tesseract installed. Linux and Windows. SPDW Factory Lab, MIT licence."""
import hashlib
import hmac
import json
import os
import pathlib
import queue
import secrets
import shutil
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time

VERSION = "1.1"
PORT, FIND_PORT = 47811, 47812
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # 32: no I, O, 0, 1
KEEP, MAX_TEXT, MAX_REPLY = 20, 100_000, 400_000
MAX_PICTURE, PICTURES = 8 << 20, {"png", "jpg", "jpeg", "bmp", "pgm"}
LANGUAGES = {"eng": "English", "ita": "Italiano", "fra": "Français", "deu": "Deutsch", "spa": "Español", "jpn": "日本語"}
HOLD, PLUGIN_TEXT = 20, 7900  # seconds; characters that fit in the clipboard of the console


def new_code():
    c = "".join(secrets.choice(ALPHABET) for _ in range(12))
    return "-".join((c[:4], c[4:8], c[8:]))


def code_key(code):
    return hashlib.pbkdf2_hmac("sha256", code.replace("-", "").encode(), b"rtext-link-1", 4096)


def mac(key, *parts):
    return hmac.digest(key, b"".join(parts), "sha256")


def mix(key, way, data):
    pad = b"".join(hmac.digest(key, way + b"k" + struct.pack("<I", i), "sha256") for i in range((len(data) + 31) // 32))[:len(data)]
    return (int.from_bytes(data, "little") ^ int.from_bytes(pad, "little")).to_bytes(len(data), "little")


class Share:
    """The texts that wait for the console, and the ones that came from it."""

    def __init__(self, code):
        self.lock, self.items, self.seq = threading.Condition(), [], 0
        self.waiting = 0
        self.epoch, self.came, self.seen, self.refused = secrets.randbits(31) | 1, queue.Queue(), 0.0, 0.0
        self.pictures = queue.Queue()
        self.set_code(code)

    def set_code(self, code):
        self.code, self.key = code, code_key(code)

    def add(self, text):
        with self.lock:
            self.seq += 1
            self.items = (self.items + [(self.seq, text, time.time())])[-KEEP:]
            self.lock.notify_all()

    def forget(self):
        with self.lock:
            self.items = []

    def wait(self, epoch, since):
        """For the plugin: the answer comes when there is a text, or after a while without one. Only the last text."""
        with self.lock:
            self.waiting += 1
            try:
                if epoch == self.epoch:
                    self.lock.wait_for(lambda: self.seq > since, HOLD)
                    new = self.seq > since and self.items
                else:  # it has just started: not something copied hours ago
                    new = self.items and time.time() - self.items[-1][2] < 600
                head = b"O" + struct.pack("<II", self.epoch, self.seq)
                if not new:
                    return head + struct.pack("<H", 0)
                raw = self.items[-1][1][:PLUGIN_TEXT].encode()
                return head + struct.pack("<HII", 1, self.seq, len(raw)) + raw
            finally:
                self.waiting -= 1
                self.seen = time.time()

    def answer(self, request):
        op, body = request[:1], request[1:]
        if op == b"S":
            text = body.decode("utf-8", "replace")[:MAX_TEXT]
            # the console sends back what it copied from here: nothing new
            with self.lock:
                back = any(flat(text) and flat(i[1]).startswith(flat(text)) for i in self.items[-5:])
            if not back:
                self.came.put(text)
            return b"O"
        if op == b"I" and len(body) > 100:
            kind = body[:31].split(b"\0")[0].decode("ascii", "replace").lower()
            if kind in PICTURES:
                self.pictures.put((kind, body[31:]))
                return b"O"
            return b"E"
        if op == b"W" and len(body) == 8:
            return self.wait(*struct.unpack("<II", body))
        if op == b"P" and len(body) == 8:
            epoch, since = struct.unpack("<II", body)
            with self.lock:
                # a console that starts now gets only the last text, not everything that was copied before
                new = [i for i in self.items if i[0] > since] if epoch == self.epoch else self.items[-1:]
                out, size = [], 0
                for seq, text, _ in reversed(new):
                    raw = text.encode()
                    size += len(raw) + 8
                    if size > MAX_REPLY:
                        break
                    out.append(struct.pack("<II", seq, len(raw)) + raw)
                return b"O" + struct.pack("<IIH", self.epoch, self.seq, len(out)) + b"".join(reversed(out))
        return b"E"


def flat(text):
    return "".join(text.split())


def read_n(conn, n):
    data = b""
    while len(data) < n:
        part = conn.recv(n - len(data))
        if not part:
            raise ConnectionError
        data += part
    return data


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        share, conn = self.server.share, self.request
        conn.settimeout(5)
        try:
            challenge = secrets.token_bytes(16)
            conn.sendall(b"RTL1" + challenge)
            nonce, head = read_n(conn, 16), read_n(conn, 4)
            size = struct.unpack("<I", head)[0]
            if size > MAX_PICTURE + 32:
                return
            sealed, tag = read_n(conn, size), read_n(conn, 32)
            key = mac(share.key, b"session", challenge, nonce)
            if not hmac.compare_digest(tag, mac(key, b"Vm", head, sealed)):
                share.refused = time.time()
                time.sleep(1)
                return
            reply = mix(key, b"P", share.answer(mix(key, b"V", sealed)))
            head = struct.pack("<I", len(reply))
            conn.sendall(head + reply + mac(key, b"Pm", head, reply))
            share.seen = time.time()
        except (OSError, ConnectionError):
            pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = os.name != "nt"
    daemon_threads = True


def answer_search(host):
    """The console asks the whole network who is there."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((host, FIND_PORT))
    name = socket.gethostname()[:60].encode()
    while True:
        try:
            data, who = s.recvfrom(64)
            if data == b"RTL1?":
                s.sendto(b"RTL1!" + name, who)
        except OSError:
            time.sleep(1)


def start(share, host=""):
    server = Server((host, PORT), Handler)
    server.share = share
    threading.Thread(target=server.serve_forever, daemon=True).start()
    threading.Thread(target=answer_search, args=(host,), daemon=True).start()
    return server


def config_path():
    base = os.environ.get("APPDATA") or os.environ.get("XDG_CONFIG_HOME") or pathlib.Path.home() / ".config"
    return pathlib.Path(base) / "rtext-link.json"


def language():
    import locale
    try:
        name = (locale.getlocale()[0] or os.environ.get("LANG", "")).lower()
    except ValueError:
        name = ""
    for start, code in (("it", "ita"), ("fr", "fra"), ("de", "deu"), ("ger", "deu"), ("es", "spa"), ("spa", "spa"), ("ja", "jpn")):
        if name.startswith(start):
            return code
    return "eng"


def load():
    try:
        c = json.loads(config_path().read_text())
        if len(c["code"].replace("-", "")) == 12:
            return {"code": c["code"], "auto": bool(c.get("auto", True)), "language": c.get("language") if c.get("language") in LANGUAGES else language()}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        pass
    return {"code": new_code(), "auto": True, "language": language()}


def save(conf):
    p = config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        json.dump(conf, f)
    os.chmod(p, 0o600)  # the code is a password


def my_addresses():
    found = set()
    for target in ("192.168.1.1", "10.0.0.1", "172.16.0.1", "192.168.42.129"):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect((target, 9))  # nothing is sent
            found.add(s.getsockname()[0])
        except OSError:
            pass
        finally:
            s.close()
    return sorted(a for a in found if not a.startswith("127.")) or ["?"]


# ---- start with the computer
def command():
    if os.environ.get("APPIMAGE"):
        return [os.environ["APPIMAGE"], "--hidden"]
    return [sys.executable, str(pathlib.Path(__file__).resolve()), "--hidden"]


def autostart(on=None):
    """None: is it on? True or False: turns it on or off."""
    if os.name == "nt":
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
            if on:
                winreg.SetValueEx(k, "RText Link", 0, winreg.REG_SZ, subprocess.list2cmdline(command()))
            try:
                winreg.QueryValueEx(k, "RText Link")
                if on is False:
                    winreg.DeleteValue(k, "RText Link")
                return on is not False
            except OSError:
                return False
    p = pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or pathlib.Path.home() / ".config") / "autostart" / "rtext-link.desktop"
    if on:
        p.parent.mkdir(parents=True, exist_ok=True)
        run = " ".join('"' + c.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%") + '"' for c in command())
        p.write_text(f"[Desktop Entry]\nType=Application\nName=RText Link\nExec={run}\nIcon=rtext-link\n", encoding="utf-8")
    elif on is False:
        p.unlink(missing_ok=True)
    return p.exists()


# ---- reading a picture
def reader():
    """Our reader and its folder of languages, or None."""
    here, name = pathlib.Path(__file__).resolve().parent, "rtext-ocr.exe" if os.name == "nt" else "rtext-ocr"
    for d in (here, here / "ocr", here.parent / "lib" / "rtext-link", pathlib.Path("/usr/lib/rtext-link")):
        if (d / name).is_file() and (d / "tessdata").is_dir():
            return d / name, d / "tessdata"
    return None


def run(*args):
    flags = {"creationflags": 0x08000000} if os.name == "nt" else {}  # no black window
    done = subprocess.run([str(a) for a in args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120, check=False, **flags)
    if done.returncode:
        raise RuntimeError(done.stderr.decode("utf-8", "replace").strip()[-200:] or f"error {done.returncode}")
    return done.stdout.decode("utf-8", "replace")


def read_picture(path, lang, box, cut):
    """box: x, y, width, height or None. cut: makes a file with only that part, for a Tesseract that does not know boxes."""
    ours = reader()
    if ours:
        return run(ours[0], "read", ours[1], lang, path, *(box or ())).strip()
    if shutil.which("tesseract"):
        return run("tesseract", cut(box) if box else path, "stdout", "-l", lang).strip()
    raise RuntimeError("Nothing to read with: get the full RText Link, or install Tesseract")


BG, PANEL, INK, DIM, LIME, RED = "#0b0e0c", "#151a16", "#eef2ea", "#8a9487", "#c6f135", "#ff6a5c"


class Pictures:
    """The window with the picture that came: draw a box, and its text is in both clipboards."""

    def __init__(self, tk, root, conf, keep, button, label, done):
        self.tk, self.root, self.conf, self.done = tk, root, conf, done
        self.folder = pathlib.Path(tempfile.mkdtemp(prefix="rtext-link-"))
        self.list, self.at, self.top, self.count, self.job, self.results = [], -1, None, 0, 0, queue.Queue()
        self.button, self.label, self.keep = button, label, keep

    def add(self, kind, data):
        self.count += 1
        path = self.folder / f"{self.count}.{kind}"
        path.write_bytes(data)
        self.open(path, whole=kind == "pgm")  # a photo from the camera is read at once, a screenshot waits for the box

    def open(self, path, whole=False):
        self.list = (self.list + [path])[-20:]
        self.at = len(self.list) - 1
        self.show()
        if whole and self.photo:
            self.read(None)

    def build(self):
        tk, conf = self.tk, self.conf
        self.top = t = tk.Toplevel(self.root, bg=BG)
        t.title("RText Link - picture")
        t.protocol("WM_DELETE_WINDOW", self.close)
        bar = tk.Frame(t, bg=BG)
        bar.pack(fill="x", padx=12, pady=8)
        self.button(bar, "<", lambda: self.move(-1)).pack(side="left")
        self.button(bar, ">", lambda: self.move(1)).pack(side="left", padx=6)
        self.info = self.label(bar, "", 10, DIM)
        self.info.pack(side="left", padx=6)
        names = {v: k for k, v in LANGUAGES.items()}
        self.lang = tk.StringVar(value=LANGUAGES[conf["language"]])

        def pick(name):
            conf["language"] = names[name]
            self.keep()

        menu = tk.OptionMenu(bar, self.lang, *LANGUAGES.values(), command=pick)
        menu.config(bg=PANEL, fg=LIME, activebackground=PANEL, activeforeground=LIME, relief="flat", highlightthickness=1, highlightbackground="#39442f", bd=0)
        menu.pack(side="right")
        self.button(bar, "Read all", lambda: self.read(None)).pack(side="right", padx=6)
        self.canvas = tk.Canvas(t, bg=PANEL, highlightthickness=0, cursor="crosshair")
        self.canvas.pack(padx=12)
        self.canvas.bind("<Button-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.release)
        foot = tk.Frame(t, bg=BG)
        foot.pack(side="bottom", fill="x", padx=12, pady=8)
        self.button(foot, "Copy and send to the Vita", self.again).pack(side="left")
        self.button(foot, "Save the picture", self.save).pack(side="right")
        self.text = tk.Text(t, height=6, bg=PANEL, fg=INK, insertbackground=LIME, relief="flat", wrap="word", font=("Consolas" if os.name == "nt" else "monospace", 11), padx=8, pady=6)
        self.text.pack(fill="both", expand=True, padx=12, pady=(8, 0))

    def show(self):
        if not self.top:
            self.build()
        path, self.photo, self.box = self.list[self.at], None, None
        try:
            self.photo, self.k = self.load(path), 1
        except (self.tk.TclError, RuntimeError, OSError, subprocess.SubprocessError) as e:
            self.info.config(text=f"The picture does not open: {e}"[:90])
            return
        w, h = self.photo.width(), self.photo.height()
        most_w, most_h = min(1280, self.root.winfo_screenwidth() - 80), self.root.winfo_screenheight() - 330
        self.k = max(1, -(-w // most_w), -(-h // max(most_h, 200)))
        self.view = self.photo.subsample(self.k) if self.k > 1 else self.photo
        self.canvas.config(width=self.view.width(), height=self.view.height())
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.view, anchor="nw")
        self.text.delete("1.0", "end")
        self.info.config(text=f"{self.at + 1} / {len(self.list)}   Draw a box around the text")
        self.top.deiconify()
        self.top.lift()

    def load(self, path):
        ours = reader()
        if path.suffix.lower() in (".png", ".pgm") or not ours:
            return self.tk.PhotoImage(master=self.root, file=str(path))
        ppm = self.folder / "view.ppm"
        run(ours[0], "ppm", path, ppm)
        return self.tk.PhotoImage(master=self.root, file=str(ppm))

    def cut(self, box):
        x, y, w, h = box
        part = self.tk.PhotoImage(master=self.root)
        part.tk.call(part, "copy", self.photo, "-from", x, y, x + w, y + h, "-zoom", 3)
        part.write(str(self.folder / "part.png"), format="png")
        return self.folder / "part.png"

    def press(self, e):
        self.start = (e.x, e.y)
        self.canvas.delete("box")
        self.canvas.create_rectangle(e.x, e.y, e.x, e.y, outline=LIME, width=2, tags="box")

    def drag(self, e):
        self.canvas.coords("box", *self.start, e.x, e.y)

    def release(self, e):
        if not self.photo:
            return
        xs, ys = sorted((self.start[0], e.x)), sorted((self.start[1], e.y))
        x, y = max(0, xs[0]) * self.k, max(0, ys[0]) * self.k
        w, h = min(self.photo.width(), xs[1] * self.k) - x, min(self.photo.height(), ys[1] * self.k) - y
        if w >= 12 and h >= 10:
            self.read((x, y, w, h))
        else:
            self.canvas.delete("box")

    def read(self, box):
        if not self.photo:
            return
        self.job += 1
        job, path, lang = self.job, self.list[self.at], self.conf["language"]
        self.info.config(text="Reading...")
        ready = self.cut(box) if box and not reader() else None

        def work():
            try:
                self.results.put((job, read_picture(path, lang, box, lambda _: ready), None))
            except (RuntimeError, OSError, subprocess.SubprocessError) as e:
                self.results.put((job, "", str(e)))

        threading.Thread(target=work, daemon=True).start()

    def tick(self):
        while not self.results.empty():
            job, text, error = self.results.get()
            if job != self.job or not self.top:
                continue
            self.text.delete("1.0", "end")
            self.text.insert("1.0", text)
            if text:
                self.done(text)
            self.info.config(text=error or ("In the clipboard, here and on the Vita" if text else "No text found there: try a smaller box, or another language"))

    def again(self):
        text = self.text.get("1.0", "end").strip()
        if text:
            self.done(text)
            self.info.config(text="In the clipboard, here and on the Vita")

    def save(self):
        from tkinter import filedialog
        path = self.list[self.at]
        to = filedialog.asksaveasfilename(parent=self.top, defaultextension=path.suffix, initialfile=f"vita{path.suffix}")
        if to:
            shutil.copyfile(path, to)

    def move(self, step):
        if 0 <= self.at + step < len(self.list):
            self.at += step
            self.show()

    def close(self):
        self.top.destroy()
        self.top = None

    def end(self):
        shutil.rmtree(self.folder, ignore_errors=True)


def window(hidden=False):
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        sys.exit("RText Link needs Tkinter. On Debian, Ubuntu and MX Linux: sudo apt install python3-tk")
    conf = load()
    save(conf)
    share = Share(conf["code"])
    root = tk.Tk()
    root.title("RText Link")
    root.configure(bg=BG)
    root.geometry("560x620")
    root.minsize(460, 480)
    try:
        start(share)
    except OSError as e:
        root.withdraw()
        if not hidden:
            messagebox.showerror("RText Link", f"Port {PORT} is taken. Is RText Link already open?\n\n{e}")
        return
    mono = "Consolas" if os.name == "nt" else "monospace"

    def label(parent, text="", size=11, colour=INK, bold=False, **k):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=colour, font=(mono, size, "bold" if bold else "normal"), **k)

    def button(parent, text, do):
        return tk.Button(parent, text=text, command=do, bg=PANEL, fg=LIME, activebackground=LIME, activeforeground=BG, relief="flat", bd=0,
                         highlightthickness=1, highlightbackground="#39442f", font=(mono, 10), padx=10, pady=5, cursor="hand2")

    title = None
    for d in (pathlib.Path(__file__).resolve().parent, pathlib.Path("/usr/lib/rtext-link")):
        if (d / "title.png").is_file():
            root.logo = tk.PhotoImage(master=root, file=str(d / "title.png"))
            title = tk.Label(root, image=root.logo, bg=BG, bd=0)
            if (d / "icon.png").is_file():
                root.icon = tk.PhotoImage(master=root, file=str(d / "icon.png"))
                root.iconphoto(True, root.icon)
            break
    (title or label(root, "RTEXT LINK", 20, LIME, True)).pack(anchor="w", padx=18, pady=(14, 0))
    state = label(root, "", 11, DIM)
    state.pack(anchor="w", padx=18)
    box = tk.Frame(root, bg=PANEL)
    box.pack(fill="x", padx=18, pady=12)
    label(box, "Write this code on the Vita, in RText Scan: PC Link > New code", 10, DIM).pack(anchor="w", padx=12, pady=(10, 0))
    code = label(box, conf["code"], 22, INK, True)
    code.pack(anchor="w", padx=12)
    label(box, "Address of this PC: " + ", ".join(my_addresses()), 10, DIM).pack(anchor="w", padx=12, pady=(0, 10))
    row = tk.Frame(root, bg=BG)
    row.pack(fill="x", padx=18)
    auto = tk.BooleanVar(value=conf["auto"])

    def keep():
        conf["auto"] = auto.get()
        save(conf)

    tk.Checkbutton(row, text="Send what I copy by itself", variable=auto, command=keep, bg=BG, fg=INK, selectcolor=PANEL, activebackground=BG,
                   activeforeground=LIME, font=(mono, 11), highlightthickness=0, bd=0).pack(anchor="w")
    boot = tk.BooleanVar(value=autostart())
    tk.Checkbutton(row, text="Start with the computer", variable=boot, command=lambda: boot.set(autostart(boot.get())), bg=BG, fg=INK, selectcolor=PANEL, activebackground=BG,
                   activeforeground=LIME, font=(mono, 11), highlightthickness=0, bd=0).pack(anchor="w")
    label(root, "Double click a text to copy it again.", 9, DIM).pack(anchor="w", padx=18, pady=(8, 2))
    lst = tk.Listbox(root, bg=PANEL, fg=INK, selectbackground=LIME, selectforeground=BG, font=(mono, 10), relief="flat", highlightthickness=0, activestyle="none")
    lst.pack(fill="both", expand=True, padx=18)
    foot = tk.Frame(root, bg=BG)
    foot.pack(fill="x", padx=18, pady=12)
    texts, last = [], [None]

    def clipboard():
        try:
            return root.clipboard_get()
        except tk.TclError:  # empty, or a picture
            return None

    def show(text, mark):
        texts.insert(0, text)
        lst.insert(0, f"{mark} {' '.join(text.split())[:200]}")
        del texts[50:]
        lst.delete(50, "end")

    def send(text=None):
        text = text or clipboard()
        if text and text.strip():
            if len(text) > MAX_TEXT:
                text = text[:MAX_TEXT]
            share.add(text)
            show(text, "PC  >")

    def copy(text):
        root.clipboard_clear()
        root.clipboard_append(text)
        last[0] = text  # ours: not sent back

    def again(_):
        if lst.curselection():
            copy(texts[lst.curselection()[0]])

    def clear():
        texts.clear()
        lst.delete(0, "end")
        share.forget()

    def change():
        if messagebox.askyesno("RText Link", "Make a new code? The Vita needs it too, the old one stops working."):
            conf["code"] = new_code()
            save(conf)
            share.set_code(conf["code"])
            code["text"] = conf["code"]

    lst.bind("<Double-Button-1>", again)
    button(foot, "Send clipboard", send).pack(side="left")
    button(foot, "Clear", clear).pack(side="left", padx=8)

    def found(text):
        copy(text)
        share.add(text[:MAX_TEXT])
        show(text, "READ>")

    pictures = Pictures(tk, root, conf, keep, button, label, found)

    def choose():
        from tkinter import filedialog
        path = filedialog.askopenfilename(parent=root, filetypes=[("Pictures", "*.png *.jpg *.jpeg *.bmp *.pgm"), ("All", "*")])
        if path:
            pictures.open(pathlib.Path(path))

    button(foot, "Read a picture", choose).pack(side="left")
    button(foot, "New code", change).pack(side="right")

    def theirs():
        from tkinter import simpledialog
        text = simpledialog.askstring("RText Link", "The code that the Quick Menu of the Vita shows:", parent=root)
        if text is None:
            return
        c = "".join(x for x in text.upper() if x in ALPHABET)
        if len(c) != 12:
            messagebox.showerror("RText Link", "The code has 12 characters, without I, O, 0 and 1.")
            return
        conf["code"] = "-".join((c[:4], c[4:8], c[8:]))
        save(conf)
        share.set_code(conf["code"])
        code["text"] = conf["code"]

    button(box, "The Vita shows a code? Write it here", theirs).pack(anchor="w", padx=12, pady=(0, 12))
    last[0] = clipboard()  # what was copied before the start stays here

    def tick():
        while not share.came.empty():
            text = share.came.get()
            if text == last[0]:
                continue
            copy(text)
            show(text, "VITA>")
        while not share.pictures.empty():
            pictures.add(*share.pictures.get())
        pictures.tick()
        now = clipboard()
        if now is not None and now != last[0]:
            last[0] = now
            if auto.get():
                send(now)
        t = time.time()
        if share.waiting or t - share.seen < 6:
            state.config(text="* Vita connected", fg=LIME)
        elif t - share.refused < 8:
            state.config(text="* A Vita tried with another code", fg=RED)
        else:
            state.config(text="o Waiting for the Vita (open RText Scan, same network)", fg=DIM)
        root.after(500, tick)

    tick()
    if hidden:
        root.iconify()
    try:
        root.mainloop()
    finally:
        pictures.end()


if __name__ == "__main__":
    try:
        window("--hidden" in sys.argv[1:])
    except KeyboardInterrupt:
        sys.exit(0)
