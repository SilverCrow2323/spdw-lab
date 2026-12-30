"""Every thing in list.txt has a diary in its cards, and the version that is there now is its first line."""
import os, re, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(name): return open(os.path.join(HERE, name), encoding="utf-8").read()
class Diary(unittest.TestCase):
    def test_diary(self):
        now = None
        for line in read("list.txt").splitlines():
            if line.startswith("@"): now = line.split("|")[2]
            if line.startswith("%"):
                own = line.startswith("%it ")
                name = line[4:] if own else line[1:]
                m = re.search(r"^## %s\n\n- (.+?), (\d\d/\d\d/\d{4})\. .+ %s: .+" % (("Diario", "Esito") if own else ("Diary", "Result")), read(name), re.M)
                self.assertTrue(m, name + ": no diary")
                self.assertEqual(m.group(1), now, name)
if __name__ == "__main__": unittest.main()
