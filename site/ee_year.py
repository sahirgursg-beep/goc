"""Data-driven guide: who Express Entry invited this year, rebuilt from draws.json on every build."""
from collections import defaultdict
from html import escape as e


def guide(draws, CAT, fmt, human):
    year = max(d["date"][:4] for d in draws)
    rows = sorted((d for d in draws if d["date"].startswith(year)), key=lambda d: (d["date"], d["number"]))
    prev = [d for d in draws if d["date"].startswith(str(int(year) - 1))]
    if len(rows) < 5:
        return None
    tot = sum(d["invitations"] or 0 for d in rows)
    by = defaultdict(list)
    for d in rows:
        by[d["category"]].append(d)
    stats = []
    for k, v in by.items():
        inv = sum(d["invitations"] or 0 for d in v)
        crs = [d["crs_cutoff"] for d in v if d.get("crs_cutoff")]
        stats.append((inv, k, len(v), min(crs) if crs else None, max(crs) if crs else None, max(d["date"] for d in v)))
    stats.sort(reverse=True)
    name = lambda k: CAT.get(k, (k,))[0]
    total = defaultdict(int)  # a category gets its own page only from 3 draws on (see build.py)
    for d in draws:
        total[d["category"]] += 1
    cell = lambda k: f'<a href="/canada/express-entry/draws/{k}/">{e(name(k))}</a>' if total[k] >= 3 else e(name(k))
    trs = "".join(f'<tr><td>{cell(k)}</td><td class="num">{n}</td><td class="num">{fmt(inv)}</td>'
                  f'<td class="num">{inv / tot * 100:.0f}%</td><td class="num">{lo}–{hi}</td><td>{human(last)}</td></tr>'
                  for inv, k, n, lo, hi, last in stats)
    top, second = stats[0], stats[1]
    pnp = next((s for s in stats if s[1] == "pnp"), None)
    allprog = next((s for s in stats if s[1] == "general"), None)
    lowcat = min((s for s in stats if s[3] is not None and s[1] != "pnp"), key=lambda s: s[3])
    fr = next((s for s in stats if s[1] == "french"), None)
    fr = f" with cut-offs of {fr[3]} to {fr[4]}" if fr and fr[3] else ""
    pool = rows[-1].get("pool") or {}
    pool_total = pool.get("total")
    hi_band = pool.get("501-600")
    prev_tot = sum(d["invitations"] or 0 for d in prev)
    last = rows[-1]
    body = f"""
<p>Express Entry is Canada’s main system for selecting skilled workers for permanent residence. Candidates in the pool get a Comprehensive Ranking System (CRS) score, and Immigration, Refugees and Citizenship Canada (IRCC) invites the top-ranked people in regular rounds, called draws. This page is rebuilt from the official draw records every time a new round is published, so the figures below are always current to the latest draw.</p>
<h2>{year} so far in numbers</h2>
<p>Up to the round on {human(last["date"])}, IRCC held <b>{len(rows)} draws</b> in {year} and issued <b>{fmt(tot)} invitations to apply</b>{f", compared with {fmt(prev_tot)} in the whole of {int(year) - 1}" if prev_tot else ""}. Most of them did not go to the highest scores in the pool. They went to candidates who fit a program or a category.</p>
<div class="tablewrap"><table><thead><tr><th>Draw type</th><th class="num">Draws</th><th class="num">Invitations</th><th class="num">Share</th><th class="num">CRS cut-off range</th><th>Latest</th></tr></thead><tbody>{trs}</tbody></table></div>
<h2>What the numbers say</h2>
<ul>
<li><b>{e(name(top[1]))}</b> draws issued the most invitations: {fmt(top[0])}, or {top[0] / tot * 100:.0f}% of the year’s total. <b>{e(name(second[1]))}</b> came next with {second[0] / tot * 100:.0f}%.</li>
<li>The lowest cut-off outside provincial nominee draws was <b>{lowcat[3]}</b>, in a {e(name(lowcat[1]))} draw. Fitting a category can matter more than a high score.</li>
{f'<li>Provincial Nominee Program draws had the highest cut-offs ({pnp[3]}–{pnp[4]}) because a provincial nomination adds 600 points. Their real hurdle is getting the nomination, not the CRS score.</li>' if pnp else ""}
{f'<li>All-program draws, open to everyone regardless of category, issued {fmt(allprog[0])} invitations ({allprog[0] / tot * 100:.0f}%).</li>' if allprog else '<li>There has been no all-program draw this year: every round targeted a program or a category.</li>'}
</ul>
<h2>Where the pool stands</h2>
<p>{f"On {e(last.get('pool_as_of', ''))}, the pool held <b>{fmt(pool_total)}</b> candidates, of whom {fmt(hi_band)} scored 501 to 600. " if pool_total and hi_band else ""}Only a small share of the pool scores high enough for the Canadian Experience Class cut-offs above, while candidates who fit a category have been invited with much lower scores.</p>
<h2>What this means for your profile</h2>
<ol>
<li><b>Check which categories you qualify for.</b> Category eligibility depends on your work experience in specific occupations or on your French ability. Read the current category rules on IRCC’s site.</li>
<li><b>French is the biggest lever.</b> French proficiency both adds CRS points and opens the French-language category, which issued the most invitations this year{fr}.</li>
<li><b>Canadian work experience</b> opens the Canadian Experience Class, the other large stream of invitations.</li>
<li><b>Know your score precisely.</b> Use the <a href="/canada/express-entry/crs-calculator/">CRS calculator</a> and the <a href="/canada/express-entry/clb-converter/">IELTS to CLB converter</a>, then compare it with recent cut-offs for the draw types you fit.</li>
</ol>
<p>If you are invited, you have 60 days to submit a complete application for permanent residence.</p>
"""
    return {
        "slug": f"express-entry-{year}-draws-analysis",
        "title": f"Express Entry in {year}: who got invited, and with what score",
        "short": f"Express Entry {year} analysis",
        "desc": f"An analysis of every Express Entry draw in {year}: invitations by program and category, CRS cut-off ranges, and what they mean for your profile. Updated after each draw.",
        "tool": ("/canada/express-entry/draws/", "See every Express Entry draw"),
        "body": body,
        "sources": [("IRCC: Express Entry rounds of invitations", "https://www.canada.ca/en/immigration-refugees-citizenship/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html"),
                    ("IRCC: Express Entry category-based selection", "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/submit-profile/rounds-invitations/category-based-selection.html")],
    }
