#!/usr/bin/env python3
"""UK Register of Worker and Temporary Worker licensed sponsors: daily snapshot and diff.

Source: GOV.UK publication "Register of licensed sponsors: workers" (Home Office).
The CSV is replaced on most working days and its filename carries the date.

What this script does, using only the standard library:
1. Asks the GOV.UK Content API which CSV is current.
2. Stops if that version has already been processed.
3. Downloads it, validates the shape, normalizes rows.
4. Compares with the previous snapshot: sponsors added, removed, rating/type changed.
5. Writes data/uk-sponsors/:
     latest.csv.gz       normalized current register (one row per sponsor + route)
     diffs/YYYY-MM-DD.json   what changed in that version
     history.csv         one line per version: totals and change counts
     state.json          the last processed version
If validation fails it exits non-zero and writes nothing, so a person can look first.
"""
import csv, gzip, io, json, os, re, sys, unicodedata, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

CONTENT_API = "https://www.gov.uk/api/content/government/publications/register-of-licensed-sponsors-workers"
OUT = Path(os.environ.get("UK_SPONSORS_DIR", Path(__file__).resolve().parent.parent / "data" / "uk-sponsors"))
COLUMNS = ["Organisation Name", "Town/City", "County", "Type & Rating", "Route"]
MAX_DROP = 0.10   # refuse a version that loses more than 10% of rows at once
MIN_ROWS = 50_000  # the register has well over 100k rows; anything tiny is a broken file
UA = "VisaTide data pipeline (+https://visatide.com)"


def fetch(url, timeout=120):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def current_csv():
    """Return (url, version_date) of the current register CSV."""
    meta = json.loads(fetch(CONTENT_API))
    atts = meta.get("details", {}).get("attachments", [])
    for a in atts:
        url = a.get("url", "")
        if url.lower().endswith(".csv") and "worker" in (a.get("title", "") + url).lower():
            m = re.search(r"(\d{4}-\d{2}-\d{2})", url)
            if not m:
                raise SystemExit(f"Cannot find a date in the CSV filename: {url}")
            return url, m.group(1)
    raise SystemExit("No CSV attachment found on the GOV.UK page; the page layout may have changed.")


def clean(s):
    s = unicodedata.normalize("NFC", s or "").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def parse(raw):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    reader = csv.reader(io.StringIO(text))
    header = [clean(h) for h in next(reader)]
    if header[:5] != COLUMNS:
        raise SystemExit(f"Unexpected columns: {header[:8]} (expected {COLUMNS})")
    rows = {}
    for r in reader:
        if not any(x.strip() for x in r):
            continue
        r = [clean(x) for x in (r + [""] * 5)[:5]]
        name, town, county, rating, route = r
        if not name:
            continue
        key = "|".join([name.casefold(), town.casefold(), county.casefold(), route.casefold()])
        rows[key] = {"name": name, "town": town, "county": county, "rating": rating, "route": route}
    return rows


def load_snapshot(path):
    if not path.exists():
        return None
    rows = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            key = "|".join([r["name"].casefold(), r["town"].casefold(), r["county"].casefold(), r["route"].casefold()])
            rows[key] = r
    return rows


def save_snapshot(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["name", "town", "county", "rating", "route"])
        w.writeheader()
        for k in sorted(rows):
            w.writerow(rows[k])
    tmp.replace(path)


def diff(old, new):
    added = [new[k] for k in sorted(new.keys() - old.keys())]
    removed = [old[k] for k in sorted(old.keys() - new.keys())]
    changed = [{"name": new[k]["name"], "town": new[k]["town"], "county": new[k]["county"], "route": new[k]["route"],
                "from": old[k]["rating"], "to": new[k]["rating"]}
               for k in sorted(old.keys() & new.keys()) if old[k]["rating"] != new[k]["rating"]]
    return added, removed, changed


def validate(old, new):
    if len(new) < MIN_ROWS:
        raise SystemExit(f"Only {len(new)} rows; refusing (minimum {MIN_ROWS}).")
    if old and len(new) < len(old) * (1 - MAX_DROP):
        raise SystemExit(f"Rows fell from {len(old)} to {len(new)} (more than {MAX_DROP:.0%}); needs a human check.")


def summarize(rows):
    orgs = {(r["name"].casefold(), r["town"].casefold()) for r in rows.values()}
    return len(rows), len(orgs), Counter(r["route"] for r in rows.values())


def run(raw, version, source_url):
    state_path = OUT / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if state.get("version") == version:
        print(f"Version {version} already processed.")
        return False
    new = parse(raw)
    old = load_snapshot(OUT / "latest.csv.gz")
    validate(old, new)
    n_rows, n_orgs, routes = summarize(new)
    record = {"version": version, "source": source_url, "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "previous_version": state.get("version"), "rows": n_rows, "organisations": n_orgs,
              "routes": dict(routes.most_common())}
    if old is None:
        record["baseline"] = True
        added = removed = changed = []
    else:
        added, removed, changed = diff(old, new)
        record.update(added=added, removed=removed, rating_changes=changed)
    (OUT / "diffs").mkdir(parents=True, exist_ok=True)
    (OUT / "diffs" / f"{version}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    hist = OUT / "history.csv"
    first = not hist.exists()
    with hist.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if first:
            w.writerow(["version", "rows", "organisations", "added", "removed", "rating_changes", "skilled_worker_rows"])
        w.writerow([version, n_rows, n_orgs, len(added), len(removed), len(changed), routes.get("Skilled Worker", 0)])
    save_snapshot(OUT / "latest.csv.gz", new)
    state_path.write_text(json.dumps({"version": version, "source": source_url, "rows": n_rows}, indent=1) + "\n")
    print(f"{version}: {n_rows} rows, {n_orgs} organisations, +{len(added)} -{len(removed)} ~{len(changed)}")
    return True


def main():
    url, version = current_csv()
    state_path = OUT / "state.json"
    if state_path.exists() and json.loads(state_path.read_text()).get("version") == version:
        print(f"Version {version} already processed.")
        return
    run(fetch(url, timeout=300), version, url)


if __name__ == "__main__":
    main()
