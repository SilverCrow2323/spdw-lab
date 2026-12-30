import datetime, io, json, sys, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import find as F
DAY = datetime.date(2027, 1, 10)
def zipped(*n):
    b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); [z.writestr(x, "x") for x in n]; z.close(); return b.getvalue()
ONE = "# ZZ\n```\n*main\nur0:tai/zz.suprx\n```\n"
class Web:
    def __init__(s): s.repos, s.alive, s.hub, s.brew, s.ours = {}, [], [], [], "https://github.com/a/old/releases"
    def repo(s, name, files, readme, tag="v1.0"): s.repos[name] = (files, readme, tag)
    def __call__(s, u):
        if u.startswith(F.APP): return s.ours.encode()
        if u == F.ALIVE: return json.dumps([dict(id=i, n=i.upper(), cid="plugins", l=[dict(u="https://github.com/%s/releases" % r)]) for i, r in s.alive]).encode()
        if u.startswith(F.BREW):
            if u.count("/") == 5 and u.endswith(("plugins/", "dev/")): return ('<main><a href="/vita/new/">' + "".join(f'<a href="/vita/{x}/">' for x, _ in s.brew)).encode()
            return ('github.com/site/logo <main><h1>Brew &amp; Co</h1>' + dict((f"/vita/{x}/", f"https://github.com/{r}" if r else "") for x, r in s.brew)[u[len(F.BREW):]]).encode()
        if "/search/" in u: return json.dumps(dict(items=[dict(full_name=r, name=r.split("/")[1]) for r in s.hub])).encode()
        if "api.github.com/repos/" in u:
            r = "/".join(u.split("/")[4:6]); f, _, t = s.repos[r]
            if u.endswith("/latest"): return json.dumps(dict(tag_name=t, published_at="2027-01-09T0", assets=[dict(name=n, size=len(d), browser_download_url=f"https://github.com/{r}/releases/download/{t}/{n}") for n, d in f.items()])).encode()
            return json.dumps(dict(name=r.split("/")[1], description="Does | things", owner=dict(login=r.split("/")[0]))).encode()
        p = u.split("/")
        if "raw." in u: return s.repos[p[3] + "/" + p[4]][1].encode()
        return s.repos[p[3] + "/" + p[4]][0][p[-1]]
class T(unittest.TestCase):
    def setUp(s): s.d = Path(tempfile.mkdtemp()); s.w = Web()
    def go(s): return F.main(s.d / "r.md", get=s.w, today=DAY, root=s.d)
    def found(s): return F.read(s.d / "candidates.txt")
    def test_all(s):
        w = s.w; w.alive = [("x", "a/x")]; w.brew = [("b0", "a/b0")]; w.hub = ["a/h0"]; s.go(); s.assertEqual(s.found(), {})
        w.repo("a/zz", {"zz.suprx": b"SCE\0a"}, ONE); w.repo("a/multi", {"m.zip": zipped("m/a.suprx", "m/b.skprx")}, "*KERNEL\nur0:tai/b.skprx\n"); w.repo("a/hub", {"zz.suprx": b"SCE\0a"}, ONE); w.repo("a/game", {"g.vpk": zipped("eboot.bin", "m.suprx")}, "a game")
        w.alive += [("zz", "a/zz"), ("old", "a/old")]; w.brew += [("multi", "a/multi"), ("nogit", None)]; w.hub += ["a/hub", "a/game"]; n = "\n".join(s.go()); f = s.found()
        s.assertEqual(set(f), {"found-a-zz", "found-a-multi", "found-a-hub"}); z = f["found-a-zz"][1]
        s.assertIn("+https://github.com/a/zz/releases/download/v1.0/zz.suprx|5|", z); s.assertIn("#main|ur0:tai/zz.suprx", z); s.assertIn("=Does / things", z); s.assertNotIn("\n~", z)
        s.assertIn("|Brew & Co", f["found-a-multi"][1]); s.assertIn("*KERNEL b.skprx", f["found-a-multi"][1]); s.assertIn("\n~", f["found-a-hub"][1]); s.assertNotIn("\n+", f["found-a-hub"][1] + f["found-a-multi"][1]); s.assertIn("nogit", n)
        s.assertEqual(s.go(), []); s.assertEqual(s.found(), f)
        w.repo("a/zz", {"zz.suprx": b"SCE\0b"}, ONE, "v1.1"); w.ours += " https://github.com/a/multi/x"; s.go(); f = s.found(); s.assertEqual(f["found-a-zz"][0], 2); s.assertNotIn("found-a-multi", f)
    def test_no_flood(s):
        w = s.w; s.go(); w.alive = [(f"p{i}", f"a/p{i}") for i in range(12)]; [w.repo(f"a/p{i}", {"zz.suprx": b"SCE\0"}, ONE) for i in range(12)]; w.alive0 = 1
        s.go(); s.assertLessEqual(len(s.found()), F.MOST); [s.go() for _ in range(3)]; s.assertEqual(len(s.found()), 12)
if __name__ == "__main__": unittest.main()
