import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import uk_going_rates as g

HEAD = "<tr><th>SOC 2020 occupation code</th><th>Examples of related job titles (non-exclusive)</th><th>Going rate (SW – options A and D)</th><th>90% of going rate (SW – option B)</th><th>80% of going rate (SW – option C)</th><th>70% of going rate (SW – option E)</th><th>Eligible for PhD points (SW)?</th></tr>"
ROW = "<tr><td>{c} Test job</td><td><ul><li>Alpha</li><li>Beta</li></ul></td><td>£88,100 (£45.18 per hour)</td><td>£79,300 (£40.67 per hour)</td><td>Not applicable</td><td>£61,600 (£31.59 per hour)</td><td>Yes</td></tr>"


def body(n1=91, n1a=170):
    t = lambda n: "<table>" + HEAD + "".join(ROW.format(c=1000 + i) for i in range(n)) + "</table>"
    return "<h2>Table 1: Eligible</h2>" + t(n1) + "<h2>Table 1a: Additional</h2>" + t(n1a)


class T(unittest.TestCase):
    def test_parse(self):
        d = g.build(body())
        r = d["rqf6"][0]
        self.assertEqual(r["code"], "1000")
        self.assertEqual(r["rate"], (88100, 45.18))
        self.assertIsNone(r["p80"])
        self.assertEqual(r["examples"], ["Alpha", "Beta"])
        self.assertTrue(r["phd"])
        self.assertEqual(len(d["medium"]), 170)

    def test_rejects_small(self):
        with self.assertRaises(ValueError):
            g.build(body(n1=5))

    def test_money(self):
        self.assertEqual(g.money("£33,400 (£17.13 per hour)"), (33400, 17.13))
        self.assertIsNone(g.money("Not applicable"))


if __name__ == "__main__":
    unittest.main()
