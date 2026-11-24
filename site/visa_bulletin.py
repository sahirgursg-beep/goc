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
        body += f'<tr><td>{e(NAMES[cat])}</td>{cells}</tr>'
    return f'<div class="tablewrap"><table><thead>{head}</thead><tbody>{body}</tbody></table></div>'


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
    note_prev = f" Changes are shown against the {pm} bulletin." if prev else " This is the first bulletin VisaTide holds; month-to-month changes will appear from next month."
    body = intro(f"Visa Bulletin for {mname}",
                 f"Final action dates and dates for filing for family and employment green cards, from the U.S. Department of State.{note_prev}",
                 [("/", "VisaTide"), (BASE + "/", "Visa Bulletin")])
    body += f"""<section><div class="wrap">{checker}</div></section>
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
    return {"month": mname, "eb2_india": cur["final_action"]["employment"]["EB2"]["india"], "eb2_all": cur["final_action"]["employment"]["EB2"]["all"]}
