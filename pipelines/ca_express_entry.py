#!/usr/bin/env python3
"""Canada Express Entry rounds of invitations: full history, normalized.

Source: IRCC's own JSON behind the "Express Entry rounds of invitations" page
(https://www.canada.ca/en/immigration-refugees-citizenship/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html).

Writes data/ca-express-entry/:
  draws.json   every round, newest first, numbers as numbers, HTML removed
  draws.csv    the same, flat
  pool.csv     CRS score distribution of the pool reported with each round
  state.json   latest draw number and the draws added in the last update
Refuses (exit non-zero, writes nothing) if the feed shrinks or loses required fields.
"""
import csv, html, json, os, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

FEED = "https://www.canada.ca/content/dam/ircc/documents/json/ee_rounds_123_en.json"
OUT = Path(os.environ.get("CA_EE_DIR", Path(__file__).resolve().parent.parent / "data" / "ca-express-entry"))
UA = "VisaTide data pipeline (+https://visatide.com)"

# dd1..dd18 are the pool's CRS ranges, in the order IRCC's page shows them.
POOL = [("601-1200", "dd1"), ("501-600", "dd2"), ("451-500", "dd3"), ("491-500", "dd4"), ("481-490", "dd5"),
        ("471-480", "dd6"), ("461-470", "dd7"), ("451-460", "dd8"), ("401-450", "dd9"), ("441-450", "dd10"),
        ("431-440", "dd11"), ("421-430", "dd12"), ("411-420", "dd13"), ("401-410", "dd14"), ("351-400", "dd15"),
        ("301-350", "dd16"), ("0-300", "dd17"), ("total", "dd18")]

CATEGORIES = [  # (slug, pattern on drawName), first match wins
    ("senior-managers", r"senior manager"), ("physicians", r"physician"), ("military", r"military"),
    ("cec", r"canadian experience"), ("pnp", r"provincial nominee"), ("fsw", r"federal skilled worker"),
    ("fst", r"federal skilled trades"), ("french", r"french"), ("healthcare", r"health"), ("stem", r"stem|science, technology"),
    ("trades", r"trade"), ("transport", r"transport"), ("agriculture", r"agricultur"), ("education", r"education"),
    ("general", r"no program specified|general"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def num(s):
    s = re.sub(r"[^\d]", "", str(s or ""))
    return int(s) if s else None


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))).strip()


def date(r):
    d = str(r.get("drawDate") or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
        return d
    for src in (r.get("drawDateFull"), d):
        try:
            return datetime.strptime(text(src), "%B %d, %Y").strftime("%Y-%m-%d")
        except (TypeError, ValueError):
            pass
    return None


def category(name):
    n = name.lower()
    for slug, pat in CATEGORIES:
        if re.search(pat, n):
            return slug
    return "other"


def normalize(feed):
    rounds = feed.get("rounds")
    if not isinstance(rounds, list) or not rounds:
        raise SystemExit("Feed has no 'rounds' list; the format may have changed.")
    out = []
    for r in rounds:
        rid = re.sub(r"[^0-9a-z]", "", str(r.get("drawNumber") or "").lower())  # e.g. "453", "91a"
        n, d = num(rid), date(r)
        if n is None or d is None:
            raise SystemExit(f"Round without number or date: {r.get('drawNumber')!r} {r.get('drawDate')!r}")
        name = text(r.get("drawName"))
        out.append({
            "id": rid, "number": n, "date": d, "name": name, "category": category(name),
            "invitations": num(r.get("drawSize")), "crs_cutoff": num(r.get("drawCRS")),
            "programs": text(r.get("drawText2")) or None,
            "draw_time_utc": text(r.get("drawDateTime")) or None,
            "tie_break": text(r.get("drawCutOff")) or None,
            "pool_as_of": text(r.get("drawDistributionAsOn")) or None,
            "pool": {k: num(r.get(f)) for k, f in POOL} if r.get("dd18") else None,
        })
    ids = [x["id"] for x in out]
    if len(set(ids)) != len(ids):
        raise SystemExit("Duplicate draw ids in feed.")
    out.sort(key=lambda x: (x["number"], x["id"]), reverse=True)  # 91b before 91a
    return out


def validate(old, new):
    if old and len(new) < len(old):
        raise SystemExit(f"Feed shrank from {len(old)} to {len(new)} draws; needs a human check.")
    if old:
        old_by = {x["id"]: x for x in old}
        for x in new:
            o = old_by.get(x["id"])
            if o and (o["date"], o["invitations"], o["crs_cutoff"]) != (x["date"], x["invitations"], x["crs_cutoff"]):
                print(f"Note: draw {x['id']} was revised by IRCC: {o['date']}/{o['invitations']}/{o['crs_cutoff']} -> "
                      f"{x['date']}/{x['invitations']}/{x['crs_cutoff']}", file=sys.stderr)


def write(draws, old):
    OUT.mkdir(parents=True, exist_ok=True)
    old_ids = {x["id"] for x in old or []}
    added = [x for x in draws if x["id"] not in old_ids] if old else []
    (OUT / "draws.json").write_text(json.dumps(draws, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    cols = ["id", "number", "date", "category", "name", "invitations", "crs_cutoff", "programs", "tie_break", "pool_as_of"]
    with (OUT / "draws.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(draws)
    with (OUT / "pool.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "pool_as_of"] + [k for k, _ in POOL])
        for x in draws:
            if x["pool"]:
                w.writerow([x["id"], x["pool_as_of"]] + [x["pool"][k] for k, _ in POOL])
    state = {"latest": draws[0]["id"], "latest_date": draws[0]["date"], "draws": len(draws),
             "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "added_last_update": [x["id"] for x in added]}
    (OUT / "state.json").write_text(json.dumps(state, indent=1) + "\n")
    return added


def run(raw):
    draws = normalize(json.loads(raw.decode("utf-8-sig")))
    p = OUT / "draws.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    validate(old, draws)
    if old == draws:
        print(f"No change: latest draw #{draws[0]['number']}.")
        return []
    added = write(draws, old)
    print(f"{len(draws)} draws, latest #{draws[0]['number']} on {draws[0]['date']}; new: {[x['id'] for x in added] or 'baseline'}")
    return added


if __name__ == "__main__":
    run(fetch(FEED))
