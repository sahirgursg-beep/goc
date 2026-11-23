import csv, json, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipelines"))
import us_uscis_monthly as u

SAMPLE = ('Report to Congress,,,,,,,\r\nNumber of Service-Wide Forms,,,,,,,\r\n"By Month, Form Status, and Processing Time",,,,,,,\r\n'
          'For the Month of September 2026,,,,,,,\r\n'
          'Form Number,Description,Forms Received,Approvals,Denials,Pending,Pending Over 6 Months,Avg. Processing Time\r\n'
          'I-130,Petition for Alien Relative,"65,887","28,880","5,714","2,512,691","2,194,897",17.3\r\n'
          'I-485,Application to Register Permanent Residence or Adjust Status (Employment),"17,190","8,068","1,497","278,532","155,350",12.9\r\n'
          'I-751,Petition to Remove Conditions on Residence,"13,073","2,991",158,"370,542","280,638",21.2\r\n'
          'I-765,Application for Employment Authorization,"137,669","132,180","31,973","1,896,913","1,280,328",6.9\r\n'
          'N-400,Application for Naturalization,"52,297","19,187","4,227","842,677","539,333",13.5\r\n'
          'Notes,,,,,,,\r\n"1) ""Forms Received"" are ...",,,,,,,\r\n').encode()


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        u.OUT = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_parse(self):
        month, rows = u.parse(SAMPLE)
        self.assertEqual(month, "2026-09")
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["pending"], 2512691)
        self.assertEqual(rows[1]["avg_months"], 12.9)
        self.assertEqual(rows[2]["denials"], 158)
        self.assertTrue(rows[1]["description"].endswith("(Employment)"))

    def test_bad_header(self):
        with self.assertRaises(SystemExit):
            u.parse(SAMPLE.replace(b"Pending Over 6 Months", b"Pending > 6"))

    def test_no_month(self):
        with self.assertRaises(SystemExit):
            u.parse(SAMPLE.replace(b"For the Month of September 2026", b"Monthly"))

    def test_save_merges_months(self):
        m1, r1 = u.parse(SAMPLE)
        u.save({m1: SAMPLE}, {m1: r1})
        m2, r2 = u.parse(SAMPLE.replace(b"September 2026", b"October 2026"))
        u.save({m2: SAMPLE}, {m2: r2})
        rows = list(csv.DictReader((u.OUT / "monthly.csv").open()))
        self.assertEqual(len(rows), 10)
        self.assertEqual(json.loads((u.OUT / "state.json").read_text())["latest"], "2026-10")
        self.assertTrue((u.OUT / "raw" / "2026-10.csv").exists())


if __name__ == "__main__":
    unittest.main()


class LinkTests(unittest.TestCase):
    def test_finds_files_in_any_folder_and_spelling(self):
        import us_uscis_monthly as u
        html = ('<a href="https://www.uscis.gov/sites/default/files/document/reports/Appropriation_Requirement_July%202023.csv">a</a>'
                '<a href="/sites/default/files/document/data/AppropriationRequirementFebruary2023.csv">b</a>'
                '<a href="https://www.uscis.gov/sites/default/files/document/data/appropriation_requirement_january%202026_v1.0.csv">c</a>')
        months = sorted(u.month_of_url(x) for x in u.links_in(html))
        self.assertEqual(months, ["2023-02", "2023-07", "2026-01"])
