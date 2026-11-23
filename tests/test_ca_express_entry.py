import json, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import ca_express_entry as c


def rnd(n, date="2026-10-28", name="Canadian Experience Class", size="1,500", crs="520", pool=True):
    r = {"drawNumber": str(n), "drawDate": date, "drawDateFull": "October 28, 2026", "drawName": name,
         "drawSize": size, "drawCRS": crs, "drawText2": "<b>Canadian Experience Class</b>",
         "drawDateTime": "October 28, 2026 at 10:34:14 UTC", "drawCutOff": "June 4, 2026 at 21:48:22 UTC",
         "drawDistributionAsOn": "October 25, 2026"}
    if pool:
        vals = [787, 20535, 71112, 12162, 12342, 16330, 15803, 14475, 63505, 13159, 13155, 12768, 12543, 11880, 47911, 17247, 7627, 228724]
        r.update({f"dd{i + 1}": f"{v:,}" for i, v in enumerate(vals)})
    return r


def feed(*rounds):
    return json.dumps({"classes": "wb-tables", "rounds": list(rounds)}).encode()


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        c.OUT = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_normalize_and_new_draw(self):
        self.assertEqual(c.run(feed(rnd(452), rnd(451, name="Provincial Nominee Program", crs="790", pool=False))), [])
        d = json.loads((c.OUT / "draws.json").read_text())
        self.assertEqual(d[0]["invitations"], 1500)
        self.assertEqual(d[0]["category"], "cec")
        self.assertEqual(d[1]["category"], "pnp")
        self.assertEqual(d[0]["programs"], "Canadian Experience Class")
        self.assertEqual(d[0]["pool"]["total"], 228724)
        self.assertIsNone(d[1]["pool"])
        added = c.run(feed(rnd(453, name="Transport Occupations, 2026-Version 2", size="150", crs="477"), rnd(452), rnd(451, name="Provincial Nominee Program", crs="790", pool=False)))
        self.assertEqual([x["number"] for x in added], [453])
        self.assertEqual(json.loads((c.OUT / "state.json").read_text())["latest"], 453)
        self.assertEqual(len((c.OUT / "pool.csv").read_text().strip().splitlines()), 3)

    def test_pool_ranges_add_up(self):
        p = c.normalize(json.loads(feed(rnd(1))))[0]["pool"]
        self.assertEqual(sum(p[k] for k in ("491-500", "481-490", "471-480", "461-470", "451-460")), p["451-500"])
        self.assertEqual(sum(p[k] for k in ("601-1200", "501-600", "451-500", "401-450", "351-400", "301-350", "0-300")), p["total"])

    def test_unchanged_writes_nothing_new(self):
        c.run(feed(rnd(1)))
        self.assertEqual(c.run(feed(rnd(1))), [])

    def test_shrink_refused(self):
        c.run(feed(rnd(2), rnd(1)))
        with self.assertRaises(SystemExit):
            c.run(feed(rnd(2)))
        self.assertEqual(len(json.loads((c.OUT / "draws.json").read_text())), 2)

    def test_date_fallback(self):
        r = rnd(5, date="")
        self.assertEqual(c.normalize({"rounds": [r]})[0]["date"], "2026-10-28")

    def test_bad_feed_refused(self):
        with self.assertRaises(SystemExit):
            c.run(b'{"rounds": []}')


if __name__ == "__main__":
    unittest.main()
