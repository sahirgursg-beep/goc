#!/usr/bin/env python3
"""USCIS monthly report to Congress: received, approved, denied, pending and average processing time by form.

Source: USCIS "Immigration and Citizenship Data" page, item "FY22 Appropriations Reporting Requirement -
Application Processing Data for <Month>, <Year>" (CSV). USCIS links only the latest few months, so every
month we see is kept here, and a one-time backfill (BACKFILL=1) looks for older files at the same address pattern.

Writes data/us-uscis-monthly/:
  raw/YYYY-MM.csv   the files exactly as published
  monthly.csv       one row per month and form line
  state.json        months held and the latest month
Refuses (exit non-zero, writes nothing for that file) if a file's layout is not the expected one.
"""
import csv, io, json, os, re, sys, time, urllib.error, urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

PAGE = "https://www.uscis.gov/tools/reports-and-studies/immigration-and-citizenship-data"
BASE = "https://www.uscis.gov/sites/default/files/document/data/"
OUT = Path(os.environ.get("US_USCIS_DIR", Path(__file__).resolve().parent.parent / "data" / "us-uscis-monthly"))
UA = "VisaTide data pipeline (+https://visatide.com)"
HEADER = ["Form Number", "Description", "Forms Received", "Approvals", "Denials", "Pending", "Pending Over 6 Months", "Avg. Processing Time"]
FIELDS = ["month", "form", "description", "received", "approvals", "denials", "pending", "pending_6m", "avg_months"]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def num(s):
    s = (s or "").replace(",", "").strip()
    if s in ("", "-", "D", "N/A"):
        return None
    return float(s) if "." in s else int(s)


def parse(raw):
    """Return (YYYY-MM, rows) or raise SystemExit if the layout is unexpected."""
    text = raw.decode("utf-8-sig", errors="replace")
    lines = list(csv.reader(io.StringIO(text)))
    month = None
    for r in lines[:8]:
        m = re.search(r"for the month of\s+([a-z]+)\s+(\d{4})", " ".join(r), re.I)
        if m and m.group(1).lower() in MONTHS:
            month = f"{m.group(2)}-{MONTHS.index(m.group(1).lower()) + 1:02d}"
    if not month:
        raise SystemExit("Could not find 'For the Month of ...' in the file.")
    try:
        start = next(i for i, r in enumerate(lines) if [c.strip() for c in r[:8]] == HEADER)
    except StopIteration:
        raise SystemExit(f"{month}: header row not found or changed.")
    rows = []
    for r in lines[start + 1:]:
        if not r or not r[0].strip() or r[0].strip().lower().startswith(("notes", "source")):
            break
        r = (r + [""] * 8)[:8]
        rows.append(dict(zip(FIELDS, [month, r[0].strip(), re.sub(r"\s+", " ", r[1]).strip()] + [num(x) for x in r[2:]])))
    if len(rows) < 5:
        raise SystemExit(f"{month}: only {len(rows)} form rows.")
    return month, rows


def links_on_page():
    html = fetch(PAGE).decode("utf-8", errors="replace")
    return sorted(set(re.findall(r'(?:https://www\.uscis\.gov)?/sites/default/files/document/data/appropriation_requirement_[a-z0-9_.\-]+\.csv', html, re.I)))


def guesses(y, m):
    name = f"appropriation_requirement_{MONTHS[m - 1]}_{y}"
    return [BASE + name + s + ".csv" for s in ("_v1", "_v1.0", "_v2", "_v1.1", "")]


def load():
    p = OUT / "monthly.csv"
    return list(csv.DictReader(p.open(encoding="utf-8"))) if p.exists() else []


def save(raw_by_month, parsed):
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    for month, raw in raw_by_month.items():
        (OUT / "raw" / f"{month}.csv").write_bytes(raw)
    rows = [r for r in load() if r["month"] not in parsed] + [r for rs in parsed.values() for r in rs]
    rows.sort(key=lambda r: (r["month"], r["form"], r["description"]))
    with (OUT / "monthly.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    months = sorted({r["month"] for r in rows})
    (OUT / "state.json").write_text(json.dumps({"latest": months[-1], "months": months,
                                                "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=1) + "\n")


def main():
    have = {r["month"] for r in load()}
    urls = [u if u.startswith("http") else "https://www.uscis.gov" + u for u in links_on_page()]
    if os.environ.get("BACKFILL"):
        y, m = 2022, 4
        today = date.today()
        while (y, m) < (today.year, today.month):
            urls.append(("guess", y, m))
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    raw_by_month, parsed = {}, {}
    for u in urls:
        if isinstance(u, tuple):
            _, y, m = u
            if f"{y}-{m:02d}" in have or f"{y}-{m:02d}" in parsed:
                continue
            for g in guesses(y, m):
                try:
                    raw = fetch(g)
                    break
                except urllib.error.HTTPError:
                    raw = None
                time.sleep(1)
            if raw is None:
                print(f"{y}-{m:02d}: not found")
                continue
        else:
            raw = fetch(u)
        month, rows = parse(raw)
        if month not in have:
            raw_by_month[month], parsed[month] = raw, rows
            print(f"{month}: {len(rows)} form rows")
    if not parsed:
        print("No new months.")
        return
    save(raw_by_month, parsed)


if __name__ == "__main__":
    main()
