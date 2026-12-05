"""Open data downloads: CSV copies of VisaTide's main datasets and the /open-data/ page that lists them."""
import csv
import io

FILES = {
    "express-entry-draws.csv": {
        "title": "Express Entry rounds of invitations, all draws since 2015",
        "page": "/canada/express-entry/draws/",
        "about": "One row per round: draw number, date, round name, category, invitations issued, minimum CRS score and the tie-breaking rule.",
        "source": ("Immigration, Refugees and Citizenship Canada", "https://www.canada.ca/en/immigration-refugees-citizenship/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html"),
        "licence": ("Open Government Licence – Canada", "https://open.canada.ca/en/open-government-licence-canada"),
        "updated": "after every draw",
    },
    "uk-going-rates.csv": {
        "title": "UK Skilled Worker going rates by SOC 2020 occupation code",
        "page": "/uk/going-rates/",
        "about": "One row per occupation code in Tables 1 and 1a of Appendix Skilled Occupations: title, table, going rate and the 70th, 80th and 90th percentile rates (annual GBP and hourly).",
        "source": ("UK Home Office, Immigration Rules Appendix Skilled Occupations", "https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-skilled-occupations"),
        "licence": ("Open Government Licence v3.0", "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"),
        "updated": "weekly check, changes when the Immigration Rules change",
    },
}


def _csv(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def write(dist, draws, rates):
    """Write the CSV files into dist/data/ and return {file name: row count}."""
    out = dist / "data"
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    ds = sorted(draws, key=lambda d: (d.get("date") or "", d.get("number") or 0))
    rows = [[d.get("number", ""), d.get("date", ""), d.get("name", ""), d.get("category", ""), d.get("invitations", ""),
             d.get("crs_cutoff", ""), d.get("tie_break", "")] for d in ds]
    (out / "express-entry-draws.csv").write_text(
        _csv(["draw_number", "date", "round_name", "category", "invitations", "crs_cutoff", "tie_break_rule"], rows), encoding="utf-8")
    counts["express-entry-draws.csv"] = len(rows)
    rows = []
    for table, key in (("Table 1", "rqf6"), ("Table 1a", "medium")):
        for r in sorted(rates.get(key, []), key=lambda r: r["code"]):
            def g(k, i):
                v = r.get(k)
                return v[i] if v else ""
            rows.append([r["code"], r["title"], table, g("rate", 0), g("rate", 1), g("p70", 0), g("p80", 0), g("p90", 0),
                         "yes" if r.get("phd") else "no"])
    (out / "uk-going-rates.csv").write_text(
        _csv(["soc_code", "title", "table", "going_rate_gbp_year", "going_rate_gbp_hour", "p70_gbp_year", "p80_gbp_year",
              "p90_gbp_year", "phd_relevant"], rows), encoding="utf-8")
    counts["uk-going-rates.csv"] = len(rows)
    return counts


def page_body(intro, counts, e):
    cards = ""
    for name, f in FILES.items():
        cards += f"""<h2>{e(f["title"])}</h2>
<p>{e(f["about"])}</p>
<ul><li><b>Download:</b> <a href="/data/{name}">{name}</a> ({counts.get(name, 0):,} rows, UTF-8 CSV)</li>
<li><b>Source:</b> <a href="{f["source"][1]}">{e(f["source"][0])}</a></li>
<li><b>Licence:</b> contains public sector information licensed under the <a href="{f["licence"][1]}">{e(f["licence"][0])}</a></li>
<li><b>Updated:</b> {e(f["updated"])}</li>
<li><b>Browse it:</b> <a href="{f["page"]}">{e(f["title"])}</a></li></ul>"""
    body = intro("Open data", "VisaTide's immigration datasets as plain CSV files, free to download and reuse with attribution to the official source.",
                 [("/", "VisaTide"), ("/open-data/", "Open data")])
    body += f"""<section><div class="wrap prose">{cards}
<h2>On GitHub</h2>
<p>The same files, with column types in a Frictionless <code>datapackage.json</code> and a daily commit history that records every change: <a href="https://github.com/sahirgursg-beep/visatide-open-data">github.com/sahirgursg-beep/visatide-open-data</a>.</p>
<h2>How to cite</h2>
<p>Please credit the official source named above. If VisaTide's compilation saved you time, a link to <a href="https://visatide.com/">visatide.com</a> is appreciated.</p>
<p class="note">The files are rebuilt automatically from the official publications. Check the original source before relying on a figure for an application.</p>
</div></section>"""
    return body
