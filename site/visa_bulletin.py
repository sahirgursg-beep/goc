"""US Visa Bulletin pages, built from data/us-visa-bulletin/YYYY-MM.json (one file per monthly bulletin)."""
import json
from datetime import date
from html import escape as e

BASE = "/us/visa-bulletin"
SOURCE = "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html"
USCIS_CHART = "https://www.uscis.gov/green-card/green-card-processes-and-procedures/visa-availability-priority-dates/adjustment-of-status-filing-charts-from-the-visa-bulletin"
COUNTRIES = [("all", "All other countries"), ("china", "China (mainland born)"), ("india", "India"), ("mexico", "Mexico"), ("philippines", "Philippines")]
NAMES = {"F1": "F1: unmarried sons and daughters of US citizens", "F2A": "F2A: spouses and children of green card holders",
         "F2B": "F2B: unmarried sons and daughters (21+) of green card holders", "F3": "F3: married sons and daughters of US citizens",
         "F4": "F4: brothers and sisters of adult US citizens", "EB1": "EB-1: priority workers", "EB2": "EB-2: advanced degree or exceptional ability",
         "EB3": "EB-3: skilled workers and professionals", "EW": "EB-3 other workers", "EB4": "EB-4: special immigrants", "SR": "EB-4 certain religious workers",
         "EB5_UNRESERVED": "EB-5 unreserved", "EB5_RURAL": "EB-5 set-aside: rural", "EB5_HIGH_UNEMPLOYMENT": "EB-5 set-aside: high unemployment",
         "EB5_INFRASTRUCTURE": "EB-5 set-aside: infrastructure"}
SHORT = {"F1": "F1", "F2A": "F2A", "F2B": "F2B", "F3": "F3", "F4": "F4", "EB1": "EB-1", "EB2": "EB-2", "EB3": "EB-3", "EW": "EB-3 other workers",
         "EB4": "EB-4", "SR": "EB-4 religious", "EB5_UNRESERVED": "EB-5 unreserved", "EB5_RURAL": "EB-5 rural", "EB5_HIGH_UNEMPLOYMENT": "EB-5 high unemployment",
         "EB5_INFRASTRUCTURE": "EB-5 infrastructure"}


def show(v, human):
    return "Current" if v == "C" else "Unavailable" if v == "U" else human(v)


def months_between(a, b):
    """Signed months between two ISO dates (b - a), rounded to whole months."""
    da, db = date.fromisoformat(a), date.fromisoformat(b)
    return round(((db - da).days) / 30.44)


def move(cur, prev):
    if prev is None or cur == prev:
        return "" if prev is None else '<span class="note">no change</span>'
    if cur in ("C", "U") or prev in ("C", "U"):
        return f'<span class="note">was {"current" if prev == "C" else "unavailable" if prev == "U" else prev}</span>'
    n = months_between(prev, cur)
    if n == 0:
        days = (date.fromisoformat(cur) - date.fromisoformat(prev)).days
        return f'<span class="{"up" if days > 0 else "down"}">{"+" if days > 0 else "−"}{abs(days)} days</span>'
    return f'<span class="{"up" if n > 0 else "down"}">{"+" if n > 0 else "−"}{abs(n)} mo</span>'


def chart(cur, prev, part, kind, human):
    rows = cur[part][kind]
    head = "<tr><th>Category</th>" + "".join(f'<th class="num">{e(n)}</th>' for _, n in COUNTRIES) + "</tr>"
    body = ""
    for cat, vals in rows.items():
        pv = prev[part][kind].get(cat) if prev else None
        cells = "".join(f'<td class="num"><b>{show(vals[c], human)}</b>{"<br>" + move(vals[c], pv[c]) if pv else ""}</td>' for c, _ in COUNTRIES)
        body += f'<tr><td><a href="{BASE}/{cat.lower().replace("_", "-")}/">{e(NAMES[cat])}</a></td>{cells}</tr>'
    return f'<div class="tablewrap"><table><thead>{head}</thead><tbody>{body}</tbody></table></div>'


GUIDE_LINKS = {"F3": ' · <a href="/guides/f3-visa-married-children-of-us-citizens/">F-3 visa explained</a>',
               "F4": ' · <a href="/guides/f4-visa-siblings-of-us-citizens/">F-4 visa explained</a>',
               "EB2": ' · <a href="/guides/eb2-eb3-india-china-backlog/">EB-2 and EB-3 backlogs explained</a>',
               "EB3": ' · <a href="/guides/eb2-eb3-india-china-backlog/">EB-2 and EB-3 backlogs explained</a>'}


def build(pages, page, intro, human, data_dir):
    files = sorted((data_dir / "us-visa-bulletin").glob("*.json"))
    if not files:
        return None
    months = [json.loads(p.read_text()) for p in files]
    cur = months[-1]
    prev = months[-2] if len(months) > 1 else None
    mname = date.fromisoformat(cur["month"] + "-01").strftime("%B %Y")
    pm = date.fromisoformat(prev["month"] + "-01").strftime("%B %Y") if prev else None
    data_js = json.dumps({"fa": {**cur["final_action"]["family"], **cur["final_action"]["employment"]},
                          "df": {**cur["filing"]["family"], **cur["filing"]["employment"]}}, separators=(",", ":"))
    opts = "".join(f'<option value="{k}">{e(SHORT[k])}</option>' for k in NAMES)
    copts = "".join(f'<option value="{c}">{e(n)}</option>' for c, n in COUNTRIES)
    checker = f"""<div class="card"><h2 style="margin-top:0">Is my priority date current?</h2>
<form class="calcform" id="pd" novalidate><div class="four three">
<label>Category<select name="cat">{opts}</select></label>
<label>Country of chargeability<select name="cty">{copts}</select></label>
<label>Priority date<input name="pd" type="date"></label></div></form>
<div id="pdout" aria-live="polite" class="note">Choose your category and country, and enter the priority date on your I-797 receipt or approval notice.</div></div>
<script>(function(){{var D={data_js},f=document.getElementById('pd'),o=document.getElementById('pdout');
function chk(v,p){{if(v==='C')return [true,'current'];if(v==='U')return [false,'unavailable'];return [p<v,'cut-off '+new Date(v+'T12:00:00').toLocaleDateString('en-US',{{year:'numeric',month:'long',day:'numeric'}})];}}
function go(){{var c=f.elements.cat.value,k=f.elements.cty.value,p=f.elements.pd.value;var a=D.fa[c][k],b=D.df[c][k];
if(!p){{o.className='note';o.innerHTML='Final action: <b>'+(a==='C'?'current':a==='U'?'unavailable':a)+'</b> · Dates for filing: <b>'+(b==='C'?'current':b==='U'?'unavailable':b)+'</b>';return;}}
var A=chk(a,p),B=chk(b,p);o.className='';
o.innerHTML='<p><b>'+(A[0]?'Yes: your date is current for final action':'Not yet current for final action')+'</b> ('+A[1]+').</p>'+
'<p><b>'+(B[0]?'You can file under the dates for filing chart':'Not yet within the dates for filing chart')+'</b> ('+B[1]+').</p>'+
'<p class="note">A priority date is current when it is earlier than the date shown. Inside the US, USCIS announces each month which chart it accepts for adjustment of status.</p>';}}
f.addEventListener('input',go);f.addEventListener('change',go);go();}})();</script>"""

    # ---- what moved this month (from the previous bulletin)
    moved = ""
    if prev:
        items = []
        for kind, label in (("final_action", "final action"), ("filing", "dates for filing")):
            for part in ("employment", "family"):
                for k, vals in cur[kind][part].items():
                    for c, cn in COUNTRIES:
                        a, b = prev[kind][part].get(k, {}).get(c), vals[c]
                        if a is None or a == b:
                            continue
                        if a in ("C", "U") or b in ("C", "U"):
                            txt, mag = f"now {show(b, human).lower() if b in ('C', 'U') else human(b)} (was {show(a, human).lower() if a in ('C', 'U') else human(a)})", 99
                        else:
                            n = months_between(a, b)
                            d = (date.fromisoformat(b) - date.fromisoformat(a)).days
                            step = f"{abs(n)} month{'s' if abs(n) != 1 else ''}" if n else f"{abs(d)} days"
                            txt, mag = f"{'advanced' if d > 0 else 'retrogressed'} {step} to {human(b)}", abs(d) / 30.44
                        cname = cn.split(" (")[0] if c != "all" else "all other countries"
                        items.append((kind != "final_action", -mag, f'<li><a href="{BASE}/{k.lower().replace("_", "-")}/">{e(SHORT[k])}</a> {e(cname)}, {label}: {txt}</li>'))
        items.sort()
        moved = (f'<h2>What changed from {pm}</h2><ul>' + "".join(x[2] for x in items) + "</ul>") if items else f"<h2>What changed from {pm}</h2><p>No dates moved this month.</p>"
    note_prev = f" Changes are shown against the {pm} bulletin." if prev else " This is the first bulletin VisaTide holds; month-to-month changes will appear from next month."
    body = intro(f"Visa Bulletin for {mname}",
                 f"Final action dates and dates for filing for family and employment green cards, from the U.S. Department of State.{note_prev}",
                 [("/", "VisaTide"), (BASE + "/", "Visa Bulletin")])
    body += f"""<section><div class="wrap">{checker}{f'<div class="prose" style="margin-top:24px">{moved}</div>' if moved else ''}</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>Employment-based: final action dates</h2><p class="sub">A green card can be approved only if the priority date is earlier than the date shown. “Current” means no wait for a visa number.</p>
{chart(cur, prev, "final_action", "employment", human)}
<h2 style="margin-top:32px">Employment-based: dates for filing</h2><p class="sub">Earliest stage: when you may submit documents to the National Visa Center, or file for adjustment of status if USCIS accepts this chart this month.</p>
{chart(cur, prev, "filing", "employment", human)}
<h2 style="margin-top:32px">Family-sponsored: final action dates</h2>
{chart(cur, prev, "final_action", "family", human)}
<h2 style="margin-top:32px">Family-sponsored: dates for filing</h2>
{chart(cur, prev, "filing", "family", human)}
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How to read the Visa Bulletin</h2>
<p>Each month the State Department publishes two charts per category. <b>Final action dates</b> decide when a green card can actually be issued or approved. <b>Dates for filing</b> are usually later and tell you when you can start the paperwork. Find your category and the country you are charged to, usually your country of birth, then compare the date with your priority date.</p>
<p>If you are applying for adjustment of status inside the United States, USCIS says each month which of the two charts it will accept. Check <a href="{USCIS_CHART}" rel="noopener">USCIS’s adjustment of status filing charts page</a> before you file.</p>
<p class="note">Source: U.S. Department of State, <a href="{SOURCE}" rel="noopener">Visa Bulletin</a>, {mname}. VisaTide is not affiliated with the State Department or USCIS. Always confirm with the official bulletin before filing.</p>
</div></div></section>"""
    pages[BASE + "/"] = page(BASE + "/", f"Visa Bulletin {mname}: final action dates and dates for filing | VisaTide",
                             f"The {mname} Visa Bulletin: EB-1, EB-2, EB-3 and family final action dates and dates for filing for India, China, Mexico, the Philippines and all other countries, with a priority date checker.",
                             body, "vb")
    for m in months:
        mn = date.fromisoformat(m["month"] + "-01").strftime("%B %Y")
        url = f"{BASE}/{m['month']}/"
        b = intro(f"Visa Bulletin for {mn}", "The full charts as published.", [("/", "VisaTide"), (BASE + "/", "Visa Bulletin"), (url, mn)])
        b += f"""<section><div class="wrap">
<h2>Employment-based: final action dates</h2>{chart(m, None, "final_action", "employment", human)}
<h2 style="margin-top:32px">Employment-based: dates for filing</h2>{chart(m, None, "filing", "employment", human)}
<h2 style="margin-top:32px">Family-sponsored: final action dates</h2>{chart(m, None, "final_action", "family", human)}
<h2 style="margin-top:32px">Family-sponsored: dates for filing</h2>{chart(m, None, "filing", "family", human)}
<p class="note">Source: U.S. Department of State, Visa Bulletin, {mn}. <a href="{BASE}/">See the latest bulletin</a>.</p></div></section>"""
        pages[url] = page(url, f"Visa Bulletin {mn} charts | VisaTide", f"All charts from the {mn} Visa Bulletin.", b, "vb")

    # ---- one page per category and per category x country: the way people search ("EB-2 India visa bulletin")
    part_of = {k: part for part in ("family", "employment") for k in cur["final_action"][part]}
    slug = lambda k: k.lower().replace("_", "-")
    cslug = {"all": "all-countries", "china": "china", "india": "india", "mexico": "mexico", "philippines": "philippines"}
    first = date.fromisoformat(cur["month"] + "-01")

    def behind(v):
        if v in ("C", "U"):
            return ""
        d = date.fromisoformat(v)
        yrs = (first - d).days / 365.25
        return f"Applicants whose priority date is before {human(v)} can move forward, about {yrs:.1f} years before this bulletin." if yrs >= 1 else \
               f"The cutoff is {human(v)}, less than a year before this bulletin."

    def hist(k, c):
        rows = ""
        for m in reversed(months):
            pt = part_of[k]
            fa, df = m["final_action"][pt].get(k, {}).get(c), m["filing"][pt].get(k, {}).get(c)
            mn = date.fromisoformat(m["month"] + "-01").strftime("%B %Y")
            rows += f'<tr><td><a href="{BASE}/{m["month"]}/">{mn}</a></td><td class="num">{show(fa, human) if fa else "–"}</td><td class="num">{show(df, human) if df else "–"}</td></tr>'
        return f'<div class="tablewrap"><table><thead><tr><th>Bulletin</th><th class="num">Final action</th><th class="num">Dates for filing</th></tr></thead><tbody>{rows}</tbody></table></div>'

    for k in NAMES:
        pt = part_of[k]
        kurl = f"{BASE}/{slug(k)}/"
        rows = ""
        for c, cn in COUNTRIES:
            fa, df = cur["final_action"][pt][k][c], cur["filing"][pt][k][c]
            pfa = prev["final_action"][pt].get(k, {}).get(c) if prev else None
            rows += f'<tr><td><a href="{kurl}{cslug[c]}/">{e(cn)}</a></td><td class="num"><b>{show(fa, human)}</b>{"<br>" + move(fa, pfa) if prev else ""}</td><td class="num">{show(df, human)}</td></tr>'
        b = intro(f"{SHORT[k]} Visa Bulletin: {mname}", f"{e(NAMES[k])}. Final action dates and dates for filing by country.",
                  [("/", "VisaTide"), (BASE + "/", "Visa Bulletin"), (kurl, SHORT[k])])
        b += f"""<section><div class="wrap"><div class="tablewrap"><table><thead><tr><th>Country of chargeability</th><th class="num">Final action</th><th class="num">Dates for filing</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="sub" style="margin-top:12px">Choose a country for its history and what the dates mean. <a href="/guides/how-to-read-the-visa-bulletin/">How to read the Visa Bulletin</a>{GUIDE_LINKS.get(k, "")}</p>
<p class="note">Source: U.S. Department of State, <a href="{SOURCE}" rel="noopener">Visa Bulletin</a>, {mname}.</p></div></section>"""
        pages[kurl] = page(kurl, f"{SHORT[k]} Visa Bulletin {mname}: final action and filing dates by country | VisaTide",
                           f"{SHORT[k]} ({NAMES[k].split(': ', 1)[-1]}) in the {mname} Visa Bulletin: final action dates and dates for filing for India, China, Mexico, the Philippines and all other countries.", b, "vb")
        for c, cn in COUNTRIES:
            u = f"{kurl}{cslug[c]}/"
            fa, df = cur["final_action"][pt][k][c], cur["filing"][pt][k][c]
            pfa = prev["final_action"][pt].get(k, {}).get(c) if prev else None
            who = "applicants born in " + cn.split(" (")[0] if c != "all" else "applicants from all countries without their own column"
            lead = (f"In the {mname} Visa Bulletin, the {SHORT[k]} final action date for {who} is <b>{show(fa, human)}</b>"
                    f"{f' ({move(fa, pfa)})' if prev and pfa else ''}, and the date for filing is <b>{show(df, human)}</b>.")
            others = " · ".join(f'<a href="{kurl}{cslug[c2]}/">{e(n2.split(" (")[0])}</a>' for c2, n2 in COUNTRIES if c2 != c)
            b = intro(f"{SHORT[k]} {cn.split(' (')[0]}: Visa Bulletin {mname}", lead,
                      [("/", "VisaTide"), (BASE + "/", "Visa Bulletin"), (kurl, SHORT[k]), (u, cn.split(" (")[0])])
            b += f"""<section><div class="wrap prose">
<p>{behind(fa) if fa not in ("C", "U") else ("Every applicant in this category can move forward this month, whatever their priority date." if fa == "C" else "No visas can be issued in this category this month.")}</p>
<h2>History</h2>{hist(k, c)}
<h2>What this means for you</h2>
<p>Compare your priority date, shown on your I-797 notice, with the final action date. If yours is earlier, a visa number is available and your case can be approved once everything else is complete. The dates for filing chart is usually later and tells you when you can start the paperwork. If you are inside the United States, check which chart <a href="{USCIS_CHART}" rel="noopener">USCIS accepts this month</a>.</p>
<p><a class="btn" href="{BASE}/">Check your priority date</a></p>
<p>Same category, other countries: {others}</p>
<p class="note">Source: U.S. Department of State, <a href="{SOURCE}" rel="noopener">Visa Bulletin</a>, {mname}. Not legal advice.</p></div></section>"""
            pages[u] = page(u, f"{SHORT[k]} {cn.split(' (')[0]} Visa Bulletin {mname}: {show(fa, human)} | VisaTide",
                            f"{SHORT[k]} {cn.split(' (')[0]} in the {mname} Visa Bulletin: final action date {show(fa, human)}, date for filing {show(df, human)}, with history and what it means.", b, "vb")

    return {"month": mname, "eb2_india": cur["final_action"]["employment"]["EB2"]["india"], "eb2_all": cur["final_action"]["employment"]["EB2"]["all"]}
