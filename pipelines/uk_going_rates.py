#!/usr/bin/env python3
"""Skilled Worker going rates from Immigration Rules Appendix Skilled Occupations (GOV.UK).

Writes data/uk-going-rates/latest.json with Table 1 (eligible RQF 6+ occupations, used by
new applicants since 22 July 2025) and Table 1a (additional medium-skilled occupations,
only for workers whose first certificate of sponsorship predates 22 July 2025).
Validates the shape and exits non-zero without writing if anything looks wrong.
"""
import json, os, re, sys, urllib.request
from html import unescape
from pathlib import Path

API = "https://www.gov.uk/api/content/guidance/immigration-rules/immigration-rules-appendix-skilled-occupations"
PAGE = "https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-skilled-occupations"
OUT = Path(os.environ.get("UK_GOING_RATES_DIR", Path(__file__).resolve().parent.parent / "data" / "uk-going-rates"))
UA = "VisaTide data pipeline (+https://visatide.com)"


def text(h):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def money(s):
    """'£88,100 (£45.18 per hour)' -> (88100, 45.18); 'Not applicable' -> None."""
    m = re.match(r"£([\d,]+)\s*\(£([\d.]+) per hour\)", s)
    return (int(m.group(1).replace(",", "")), float(m.group(2))) if m else None


def parse_table(t):
    rows = re.findall(r"<tr.*?</tr>", t, re.S)
    head = [text(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", rows[0], re.S)]
    out = []
    for r in rows[1:]:
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)
        if len(cells) != len(head):
            raise ValueError(f"row has {len(cells)} cells, header {len(head)}")
        occ = text(cells[0])
        m = re.match(r"(\d{4})\s+(.+)", occ)
        if not m:
            raise ValueError(f"bad occupation cell: {occ!r}")
        titles = [x.strip() for x in re.split(r"<li[^>]*>|•", cells[1]) if text(x)]
        vals = [money(text(c)) for c in cells[2:6]]
        if vals[0] is None:
            raise ValueError(f"no going rate for {occ!r}")
        out.append({
            "code": m.group(1), "title": m.group(2),
            "examples": [text(x) for x in titles][:12],
            "rate": vals[0], "p90": vals[1], "p80": vals[2], "p70": vals[3],
            "phd": text(cells[6]).lower().startswith("yes"),
        })
    return head, out


def build(body):
    heads = [text(h) for h in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", body, re.S)]
    tables = re.findall(r"<table.*?</table>", body, re.S)
    if not heads[0].startswith("Table 1:") or not heads[1].startswith("Table 1a:"):
        raise ValueError(f"unexpected headings: {heads[:2]}")
    expect = ["SOC 2020 occupation code", "Examples of related job titles (non-exclusive)", "Going rate (SW – options A and D)"]
    h1, t1 = parse_table(tables[0])
    h1a, t1a = parse_table(tables[1])
    for h in (h1, h1a):
        if h[:3] != expect:
            raise ValueError(f"unexpected columns: {h}")
    if not (60 <= len(t1) <= 200 and 100 <= len(t1a) <= 300):
        raise ValueError(f"unexpected row counts {len(t1)}, {len(t1a)}")
    return {"table1": heads[0], "table1a": heads[1], "rqf6": t1, "medium": t1a}


def main():
    req = urllib.request.Request(API, headers={"User-Agent": UA})
    d = json.load(urllib.request.urlopen(req, timeout=60))
    data = build(d["details"]["body"])
    data.update(source=PAGE, updated=d.get("public_updated_at", "")[:10])
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / "latest.json"
    new = json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True)
    if p.exists() and p.read_text() == new:
        print("No change.")
        return
    p.write_text(new)
    print(f"Wrote {len(data['rqf6'])} RQF6+ and {len(data['medium'])} medium-skilled occupations, updated {data['updated']}")
    print("HEAD1", data["table1"]); print("HEAD1A", data["table1a"])
    for r in data["rqf6"][:3] + data["rqf6"][-2:]:
        print("ROW", r["code"], r["title"], r["rate"], r["p90"], r["p80"], r["p70"], r["phd"])


if __name__ == "__main__":
    sys.exit(main())
