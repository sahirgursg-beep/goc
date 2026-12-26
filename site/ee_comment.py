"""Commentary on one Express Entry draw type, computed from the draw records (newest first)."""
from datetime import date
from html import escape as e
from statistics import median


def _d(s):
    return date.fromisoformat(s)


def text(label, ds, draws, fmt, human, year):
    """ds: this category's draws, draws: every draw; both newest first."""
    last = ds[0]
    scored = [d for d in ds if d["crs_cutoff"]]
    out = []
    # latest against the one before and against the last twelve months
    if len(scored) > 1 and scored[0] is last:
        prev = scored[1]
        diff, gap = last["crs_cutoff"] - prev["crs_cutoff"], (_d(last["date"]) - _d(prev["date"])).days
        move = "the same score as" if diff == 0 else f"{abs(diff)} point{'s' if abs(diff) != 1 else ''} {'above' if diff > 0 else 'below'}"
        s = f"The latest cut-off, {last['crs_cutoff']}, is {move} the previous {e(label)} draw, held {gap} day{'s' if gap != 1 else ''} earlier on {human(prev['date'])}."
        same_type = [d["crs_cutoff"] for d in scored if (_d(last["date"]) - _d(d["date"])).days <= 365]
        if len(same_type) >= 4:
            rank = sum(c < last["crs_cutoff"] for c in same_type)
            s += (f" Over the twelve months to that draw there were {len(same_type)} {e(label)} draws with a median cut-off of {round(median(same_type))}; "
                  + ("the latest is the lowest of them." if rank == 0 and same_type.count(last["crs_cutoff"]) == 1 else
                     "the latest is the highest of them." if rank == len(same_type) - 1 else f"{rank} of them had a lower cut-off than the latest."))
        out.append(s)
    # rhythm
    recent = ds[:11]
    gaps = [(_d(a["date"]) - _d(b["date"])).days for a, b in zip(recent, recent[1:])]
    if len(gaps) >= 4:
        out.append(f"The last {len(recent)} {e(label)} draws were a median of {round(median(gaps))} days apart, with gaps from {min(gaps)} to {max(gaps)} days. "
                   "IRCC does not publish a schedule, so a usual gap is not a promise of the next date.")
    # size and weight in the year
    this = [d for d in ds if d["date"].startswith(year)]
    before = [d for d in ds if d["date"].startswith(str(int(year) - 1))]
    tot = sum(d["invitations"] or 0 for d in draws if d["date"].startswith(year))
    inv, pinv = (sum(d["invitations"] or 0 for d in x) for x in (this, before))
    if this and tot:
        s = f"In {year}, {e(label)} draws have issued {fmt(inv)} of the {fmt(tot)} Express Entry invitations so far, or {inv * 100 / tot:.0f}%." if inv * 100 / tot >= 1 else \
            f"In {year}, {e(label)} draws have issued {fmt(inv)} of the {fmt(tot)} Express Entry invitations so far, less than 1%."
        if pinv:
            s += f" In the whole of {int(year) - 1} they issued {fmt(pinv)}."
        out.append(s)
    elif not this:
        out.append(f"There has been no {e(label)} draw in {year}. The last one was on {human(last['date'])}, so its cut-off is a record of the past and not a guide to today’s score.")
    # the pool behind the latest draw
    pool, cut = last.get("pool") or {}, last["crs_cutoff"]
    if this and pool.get("total") and cut and cut <= 600:
        bands = [("601-1200", 601), ("501-600", 501), ("491-500", 491), ("481-490", 481), ("471-480", 471), ("461-470", 461), ("451-460", 451), ("441-450", 441),
                 ("431-440", 431), ("421-430", 421), ("411-420", 411), ("401-410", 401), ("351-400", 351), ("301-350", 301), ("0-300", 0)]
        over = sum(pool.get(k) or 0 for k, lo in bands if lo > cut)
        if over:
            out.append(f"In the pool IRCC reported for that draw ({e(last.get('pool_as_of') or '')}), at least {fmt(over)} of {fmt(pool['total'])} candidates were in score bands above {cut}. "
                       + ("Only those who also met the conditions of this round could be invited, which is why a high score alone was not enough." if label != "all-program" else
                          "Everyone eligible above the cut-off was invited."))
    if "nominee" in label.lower() or last["category"] == "pnp":
        out.append("A provincial nomination adds 600 points, so subtract 600 from these cut-offs to see the score candidates had without it"
                   + (f": {cut - 600} in the latest draw." if cut and cut > 600 else "."))
    return "<h2>What these draws show</h2>" + "".join(f"<p>{p}</p>" for p in out) if out else ""
