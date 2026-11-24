#!/usr/bin/env python3
"""Turn a monthly Visa Bulletin PDF (U.S. Department of State) into data/us-visa-bulletin/YYYY-MM.json.

The bulletin site blocks automated access, so each month's PDF is supplied by hand and converted here.
Usage: python tools/visa_bulletin_pdf.py visabulletin_November2026.pdf
Needs `pdftotext` (poppler). Refuses to write if the four charts are not found exactly as expected.
"""
import json, re, subprocess, sys
from datetime import datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "us-visa-bulletin"
COUNTRIES = ["all", "china", "india", "mexico", "philippines"]
FAMILY = ["F1", "F2A", "F2B", "F3", "F4"]
EMPLOYMENT = ["EB1", "EB2", "EB3", "EW", "EB4", "SR", "EB5_UNRESERVED", "EB5_RURAL", "EB5_HIGH_UNEMPLOYMENT", "EB5_INFRASTRUCTURE"]
LABEL_HINT = {"F1": "F1", "F2A": "F2A", "F2B": "F2B", "F3": "F3", "F4": "F4", "EB1": "1st", "EB2": "2nd", "EB3": "3rd", "EW": "Other Workers",
              "EB4": "4th", "SR": "Certain", "EB5_UNRESERVED": "5th Unreserved", "EB5_RURAL": "5th Set Aside:", "EB5_HIGH_UNEMPLOYMENT": "5th Set Aside:",
              "EB5_INFRASTRUCTURE": "5th Set Aside:"}
VAL = r"(C|U|\d{2}[A-Z]{3}\d{2})"
ROW = re.compile(r"^\s*(.*?)\s+" + r"\s+".join([VAL] * 5) + r"\s*$")
MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def iso(v):
    if v in ("C", "U"):
        return v
    d, m, y = int(v[:2]), MON[v[2:5]], int(v[5:])
    return f"{2000 + y if y < 70 else 1900 + y}-{m:02d}-{d:02d}"


def convert(pdf):
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    m = re.search(r"Immigrant Numbers for ([A-Z][a-z]+) (\d{4})", text)
    if not m:
        sys.exit("Bulletin month not found.")
    month = datetime.strptime(f"{m.group(1)} {m.group(2)}", "%B %Y").strftime("%Y-%m")
    rows = []
    for line in text.splitlines():
        r = ROW.match(line)
        if r:
            rows.append((r.group(1).strip(), [iso(x) for x in r.groups()[1:]]))
    if len(rows) != 30:
        sys.exit(f"Expected 30 chart rows (5+5 family, 10+10 employment), found {len(rows)}.")
    order = [("final_action", "family", FAMILY), ("filing", "family", FAMILY), ("final_action", "employment", EMPLOYMENT), ("filing", "employment", EMPLOYMENT)]
    data, i = {"month": month, "source": "U.S. Department of State, Visa Bulletin", "final_action": {}, "filing": {}}, 0
    for chart, kind, cats in order:
        block = {}
        for cat in cats:
            label, vals = rows[i]
            hint = LABEL_HINT[cat]
            if hint and label and not label.startswith(hint.split()[0]) and not hint.startswith(label.split()[0] if label else ""):
                sys.exit(f"Row {i + 1}: expected a {hint} row, found '{label}'.")
            block[cat] = dict(zip(COUNTRIES, vals))
            i += 1
        data[chart][kind] = block
    return data


if __name__ == "__main__":
    data = convert(Path(sys.argv[1]))
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{data['month']}.json"
    p.write_text(json.dumps(data, indent=1) + "\n")
    print(f"Wrote {p}")
