#!/usr/bin/env python3
"""New plugins from the places we look at, written in candidates.txt.

    GITHUB_TOKEN=... python3 tools/find.py report.md

Places: GitHub's search, the catalogue of PSVitaAlive, the pages of Brewology (Vita plugins and dev, PSP plugins).
The first time a place is read everything in it counts as already seen (seen.json): only what comes later is new.
A thing can be put in from the page only when it is one plugin, not of the kernel, with its lines written in the README
of its author, and it comes from a catalogue that people look after. The others wait (~) for us to agree how they go in."""
import datetime, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile, zlib, io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = "https://raw.githubusercontent.com/SilverCrow2323/AutoPlugin-Rt3/master/"
ALIVE = "https://raw.githubusercontent.com/VegettoSan/PSVitaAlive/main/catalog.json"
BREW = "https://store.brewology.com"
SECTIONS = ("/vita/plugins/", "/vita/dev/", "/psp/plugins/")
SEARCH = ("vita taihen in:name,description,topics,readme", "vita plugin in:name,description,topics", "vita suprx in:name,description,readme", "adrenaline plugin in:name,description,topics")
MOST = 5  # new ones in a day
KIND = (".suprx", ".skprx", ".prx")
NOT = {"silvercrow2323", "vitasdk", "henkaku", "sutajiokousagi"}


def get(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "spdw-lab"})
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        ask.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    for wait in (5, 20, 60, 0):  # a busy server answers a little later
        try:
            with urllib.request.urlopen(ask, timeout=60) as answer:
                return answer.read(60 * 1024 * 1024)
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429 or not wait:
                raise
        except (urllib.error.URLError, TimeoutError):
            if not wait:
                raise
        time.sleep(wait)


def repos_in(text):
    found = re.findall(r"github(?:usercontent)?\.com/([\w.-]+/[\w.-]+)", text)
    return {re.sub(r"\.git$", "", r).lower() for r in found}


def flat(text, most=230):
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip().replace("|", "/")
    return text if len(text) <= most else text[:most].rsplit(" ", 1)[0] + "..."


def lines_of(readme):
    """[(section, file)] as the README writes them"""
    out, section = [], None
    for row in readme.splitlines():
        row = row.strip(" `>\t")
        m = re.match(r"^\*(!?\w+)`?\s*$", row)
        if m:
            section = m[1]
            continue
        m = re.match(r"^(?:ur0|ux0):/?tai/([\w.-]+\.(?:suprx|skprx))`?\s*$", row)
        if m and section:
            out.append((section, m[1]))
    return list(dict.fromkeys(out))


def candidate(repo, trusted, page=None, title=None, get=get):
    """-> text of its record without the code, or None when it is not a plugin"""
    info = json.loads(get(f"https://api.github.com/repos/{repo}"))
    if info.get("archived") or info.get("fork") and not trusted:
        return None
    try:
        rel = json.loads(get(f"https://api.github.com/repos/{repo}/releases/latest"))
    except Exception:
        return None
    tag, assets = rel["tag_name"], {a["name"]: a for a in rel.get("assets", [])}
    parts = [n for n in assets if n.lower().endswith(KIND)]
    packs = [n for n in assets if n.lower().endswith((".zip", ".vpk"))]
    inside = []
    for n in packs:
        if assets[n].get("size", 0) < 30 * 1024 * 1024:
            try:
                inside += [n + ": " + x for x in zipfile.ZipFile(io.BytesIO(get(assets[n]["browser_download_url"]))).namelist() if x.lower().endswith(KIND)]
            except Exception:
                pass
    try:
        readme = get(f"https://raw.githubusercontent.com/{repo}/{tag}/README.md").decode("utf-8", "replace")
    except Exception:
        readme = ""
    lines = lines_of(readme)
    if not parts and not inside or not parts and not lines and all(".vpk: " in x for x in inside):
        return None  # an app with modules of its own
    name = title or info["name"]
    out = [f"|{flat(tag, 30)}|{(rel.get('published_at') or '')[:10]}|||{flat(name, 48)}"]
    out.append("=" + (flat(info.get("description")) or "No description from its author.") + f"  By {info['owner']['login']}")
    out.append(f"=Found in: {page or 'GitHub'}. Source: github.com/{repo}")
    why = None
    good = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/releases/download/[\w.-]+/[\w.-]+$")
    if len(parts) != 1 or packs or not parts[0].lower().endswith(".suprx"):
        why = ("It has more than one part, or a kernel one", "Ha più componenti, o uno del kernel")
    elif not lines or any(f.lower() != parts[0].lower() for _, f in lines) or any(s == "KERNEL" for s, _ in lines):
        why = ("Its README does not say clearly which lines it needs", "Il README non dice chiaramente quali righe servono")
    elif not trusted:
        why = ("Found by the search alone: to be looked at before it is tried", "Trovato solo con la ricerca: da controllare prima di provarlo")
    elif not good.match(assets[parts[0]]["browser_download_url"]):
        why = ("Its address cannot be used from here", "Il suo indirizzo non si può usare da qui")
    if why:
        what = ", ".join(parts + inside)[:400]
        said = "; ".join(f"*{s} {f}" for s, f in lines[:8])
        out.append(f"~{why[0]}. Files: {what}." + (f" README: {said}" if said else ""))
        out.append(f"~it {why[1]}. File: {what}." + (f" README: {said}" if said else ""))
    else:
        url = assets[parts[0]]["browser_download_url"]
        data = get(url)
        if data[:4] != b"SCE\0":
            return None
        out.append(f"+{url}|{len(data)}|{zlib.crc32(data):08X}|ur0:tai/")
        out += [f"#{s}|ur0:tai/{parts[0]}" for s, _ in lines]
        out += ["?The console starts, and it does what it says", "?It gets on with the plugins already there", "?it La console si avvia e il plugin fa quello che dice", "?it Va d'accordo con i plugin già presenti"]
    if readme and re.match(r"^[\w./-]+$", f"{repo}/{tag}"):
        out.append(f"%https://raw.githubusercontent.com/{repo}/{tag}/README.md")
    return "\n".join(out)


def read(path):
    """candidates.txt as {id: (code, rest of the record)}"""
    out = {}
    for block in re.split(r"(?m)^@", path.read_text(encoding="utf-8") if path.exists() else "")[1:]:
        m = re.match(r"([\w-]+)\|(\d+)(\|.*)", block.rstrip("\n"), re.S)
        out[m[1]] = (int(m[2]), m[3])
    return out


def id_of(repo):
    return "found-" + re.sub(r"[^a-z0-9]+", "-", repo.lower()).strip("-")


def source_of(rest):
    m = re.search(r"Source: github\.com/([\w.-]+/[\w.-]+)", rest)
    return m[1] if m else None


def places(get, today):
    """{place: {key: (repository or None, title, page)}}; a place that does not answer is left out"""
    out = {}
    try:
        rows = json.loads(get(ALIVE))
        out["PSVitaAlive"] = {r["id"]: (next(iter(sorted(repos_in(json.dumps(r.get("l", [])) + json.dumps(r.get("src", ""))) - {""})), None), r["n"], "PSVitaAlive") for r in rows if r.get("cid") in ("plugins", "customization", "system")}
    except Exception as e:
        print("PSVitaAlive:", type(e).__name__, e)
    for s in SECTIONS:
        try:
            text = get(BREW + s).decode("utf-8", "replace")
            slugs = set(re.findall(r'href="(/(?:vita|psp)/[\w-]+/)"', text)) - {f"/{c}/{x}/" for c in ("vita", "psp") for x in "new apps games emulators plugins dev guides".split()}
            if slugs:
                out["Brewology " + s] = {x: (None, x.strip("/").split("/")[1], "Brewology") for x in slugs}
        except Exception as e:
            print("Brewology", s, type(e).__name__, e)
    hub, ok = {}, True
    since = today - datetime.timedelta(days=21)
    for q in SEARCH:
        try:
            url = "https://api.github.com/search/repositories?sort=updated&per_page=50&q=" + urllib.parse.quote(f"{q} pushed:>{since}")
            for r in json.loads(get(url))["items"]:
                hub[r["full_name"].lower()] = (r["full_name"], r["name"], "GitHub")
        except Exception as e:
            ok = False
            print("GitHub:", type(e).__name__, e)
    if ok:
        out["GitHub"] = hub
    return out


def main(report, get=get, today=None, root=ROOT):
    today = today or datetime.date.today()
    seen_at, found_at = root / "seen.json", root / "candidates.txt"
    seen = json.loads(seen_at.read_text(encoding="utf-8")) if seen_at.exists() else {}
    ours = "".join(get(APP + p).decode("utf-8", "replace") for p in ("AUTOPLUG2/plugins/plugins.lua", "AUTOPLUG2/plugins/psp.lua", "AUTOPLUG2/plugins/apps.lua"))
    known = repos_in(ours)
    found, notes = read(found_at), []
    for i, (code, rest) in list(found.items()):  # in the list of the app by now, or newer
        repo = source_of(rest)
        if repo and repo.lower() in known:
            del found[i]
            notes.append(f"- {repo}: it is in the list, taken away from here")
        elif repo:
            try:
                new = candidate(repo, "Found in: GitHub." not in rest and "Found in: us" not in rest, re.search(r"Found in: ([^.]+)\.", rest)[1], rest.split("\n")[0].split("|")[-1], get)
                if new and new.split("|")[1] != rest.split("|")[1]:
                    found[i] = (code + 1, new)
                    notes.append(f"- {repo}: newer, {new.split('|')[1]}")
            except Exception as e:
                print(repo, type(e).__name__, e)
    left = MOST
    for place, things in places(get, today).items():
        first = place not in seen
        old = set(seen.get(place, []))
        if first:
            seen[place] = sorted(things)
            notes.append(f"- {place}: read for the first time, {len(things)} things count as seen")
            continue
        for key in sorted(set(things) - old):
            if left == 0:
                break  # the others tomorrow
            repo, title, page = things[key]
            try:
                if place.startswith("Brewology"):
                    text = get(BREW + key).decode("utf-8", "replace")
                    m = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
                    title = html.unescape(flat(m[1], 48)) if m else title
                    body = text[text.find("<main"):]
                    repo = next(iter(re.findall(r"github\.com/([\w.-]+/[\w.-]+)", body)), None)
                old.add(key)
                if not repo:
                    notes.append(f"- {title} ({page}): not on GitHub, to be looked at by hand" + (f" {BREW}{key}" if page == "Brewology" else ""))
                    continue
                if repo.lower() in known or repo.split("/")[0].lower() in NOT or id_of(repo) in found:
                    continue
                new = candidate(repo, page != "GitHub", page, None if page == "GitHub" else title, get)
                if new:
                    found[id_of(repo)] = (1, new)
                    left -= 1
                    notes.append(f"- new: {title} ({page}) github.com/{repo}")
            except Exception as e:
                print(place, key, type(e).__name__, e)
        seen[place] = sorted(old)
    found_at.write_text("".join(f"@{i}|{c}{r}\n" for i, (c, r) in found.items()), encoding="utf-8", newline="\n")
    seen_at.write_text(json.dumps(seen, indent=0, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    Path(report).write_text("\n".join(notes) + "\n", encoding="utf-8")
    return notes


if __name__ == "__main__":
    print("\n".join(main(sys.argv[1])) or "Nothing new")
