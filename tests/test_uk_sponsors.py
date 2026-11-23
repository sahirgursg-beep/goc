import json, os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import uk_sponsors as u

HEADER = '"Organisation Name","Town/City","County","Type & Rating","Route"\n'


def make(rows):
    return (HEADER + "".join(",".join(f'"{x}"' for x in r) + "\n" for r in rows)).encode("utf-8")


def base(n):
    return [(f"Company {i} Ltd", "London", "", "Worker (A rating)", "Skilled Worker") for i in range(n)]


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        u.OUT = Path(self.tmp.name)
        u.MIN_ROWS = 10

    def tearDown(self):
        self.tmp.cleanup()

    def test_baseline_then_diff(self):
        rows = base(100)
        self.assertTrue(u.run(make(rows), "2026-11-19", "x"))
        d0 = json.loads((u.OUT / "diffs" / "2026-11-19.json").read_text())
        self.assertTrue(d0["baseline"])
        rows2 = rows[1:] + [("New  Co Ltd", "Leeds", "West Yorkshire", "Worker (A rating)", "Skilled Worker")]
        rows2[0] = (rows2[0][0], "London", "", "Worker (B rating)", "Skilled Worker")
        self.assertTrue(u.run(make(rows2), "2026-11-20", "x"))
        d1 = json.loads((u.OUT / "diffs" / "2026-11-20.json").read_text())
        self.assertEqual([a["name"] for a in d1["added"]], ["New Co Ltd"])  # whitespace normalized
        self.assertEqual([r["name"] for r in d1["removed"]], ["Company 0 Ltd"])
        self.assertEqual(d1["rating_changes"][0]["to"], "Worker (B rating)")
        self.assertEqual(d1["previous_version"], "2026-11-19")
        self.assertEqual(len((u.OUT / "history.csv").read_text().strip().splitlines()), 3)

    def test_same_version_skipped(self):
        u.run(make(base(20)), "2026-11-19", "x")
        self.assertFalse(u.run(make(base(20)), "2026-11-19", "x"))

    def test_big_drop_refused(self):
        u.run(make(base(100)), "2026-11-19", "x")
        with self.assertRaises(SystemExit):
            u.run(make(base(50)), "2026-11-20", "x")
        self.assertFalse((u.OUT / "diffs" / "2026-11-20.json").exists())
        self.assertEqual(json.loads((u.OUT / "state.json").read_text())["version"], "2026-11-19")

    def test_wrong_columns_refused(self):
        with self.assertRaises(SystemExit):
            u.run(b'"Name","City"\n"A","B"\n', "2026-11-19", "x")

    def test_multiple_routes_kept_apart(self):
        rows = base(15) + [("Company 1 Ltd", "London", "", "Temporary Worker (A rating)", "Creative Worker")]
        u.run(make(rows), "2026-11-19", "x")
        d = json.loads((u.OUT / "diffs" / "2026-11-19.json").read_text())
        self.assertEqual(d["rows"], 16)
        self.assertEqual(d["organisations"], 15)


if __name__ == "__main__":
    unittest.main()
