"""UK Skilled Worker salary calculator and going-rate pages.

Data: data/uk-going-rates/latest.json, parsed weekly from Immigration Rules Appendix Skilled Occupations.
Rules (GOV.UK "Skilled Worker visa: your job" and "when you can be paid less", checked 2026-12-02):
  standard: higher of £41,700 or the going rate
  70% of going rate, at least £33,400: under 26, student, Graduate visa, professional training, postdoc
  80% (STEM PhD), at least £33,400; 90% (non-STEM PhD), at least £37,500
  immigration salary list: at least £33,400 and the full going rate
Going rates assume a 37.5-hour week and are pro-rated for other hours; floors are not.
"""
import json
from html import escape as e

URL = "/uk/skilled-worker-salary-calculator/"
IDX = "/uk/going-rates/"
CHECKED = "2026-12-02"
GENERAL, FLOOR, PHD_OTHER = 41700, 33400, 37500
RULES = [("https://www.gov.uk/skilled-worker-visa/your-job", "GOV.UK: Skilled Worker visa, your job"),
         ("https://www.gov.uk/skilled-worker-visa/when-you-can-be-paid-less", "GOV.UK: when you can be paid less")]

OPTIONS = [
    ("std", "Standard (most applicants)"),
    ("new", "Under 26, Student or Graduate visa, professional training, or postdoc"),
    ("stem", "Relevant PhD in a STEM subject"),
    ("phd", "Relevant PhD in a non-STEM subject"),
    ("isl", "Job on the immigration salary list"),
]


def gbp(n):
    return f"£{n:,.0f}"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def form(rows, code=None):
    opts = "".join(f'<option value="{r["code"]}"{" selected" if r["code"] == code else ""}>{r["code"]} {e(r["title"])}</option>' for r in rows)
    sit = "".join(f'<option value="{k}">{e(t)}</option>' for k, t in OPTIONS)
    return f"""<div class="card"><form id="sal" class="calcform" novalidate>
<label>Occupation code<select name="occ">{opts}</select></label>
<div class="four three"><label>Annual salary (£)<input name="pay" inputmode="decimal" autocomplete="off" placeholder="e.g. 45000"></label>
<label>Hours a week<input name="hrs" inputmode="decimal" autocomplete="off" value="37.5"></label>
<label>Your situation<select name="sit">{sit}</select></label></div>
<p class="note">Guaranteed basic gross pay only. Allowances, overtime, bonuses and expenses do not count.</p>
</form>
<div id="salout" aria-live="polite"></div></div>"""


def script(rows):
    d = {r["code"]: [r["title"], r["rate"][0], r["p90"][0] if r["p90"] else 0, r["p80"][0] if r["p80"] else 0, r["p70"][0] if r["p70"] else 0, r["phd"]] for r in rows}
    return """<script>
(function(){var D=%s,G=%d,F=%d,P=%d,f=document.getElementById('sal'),o=document.getElementById('salout');
function n(x){x=String(x||'').replace(/[,£\\s]/g,'');if(x==='')return null;var v=parseFloat(x);return isFinite(v)&&v>0?v:NaN;}
function gbp(v){return '£'+Math.round(v).toLocaleString('en-GB');}
function go(){var r=D[f.elements.occ.value],pay=n(f.elements.pay.value),h=n(f.elements.hrs.value),s=f.elements.sit.value;
if(pay===null){o.innerHTML='<p class="note">Enter the annual salary to check it.</p>';return;}
if(isNaN(pay)||h===null||isNaN(h)||h>80){o.innerHTML='<p class="note">Check the salary and hours: numbers only, up to 80 hours a week.</p>';return;}
var pct={std:1,isl:1,'new':.7,stem:.8,phd:.9}[s],col={std:1,isl:1,'new':4,stem:3,phd:2}[s],fl={std:G,isl:F,'new':F,stem:F,phd:P}[s];
if((s==='stem'||s==='phd')&&!r[5]){o.innerHTML='<p><b>This occupation code is not eligible for the PhD discount.</b> Choose another situation.</p>';return;}
var base=r[col]>fl?r[col]:Math.round(r[1]*pct),cnt=Math.min(h,48),gr=base*cnt/37.5,need=Math.max(fl,gr),counted=h>48?pay*48/h:pay,ok=counted>=need;
var why=need===fl?'the '+gbp(fl)+' salary threshold':(pct<1?Math.round(pct*100)+'%% of the going rate':'the going rate')+(cnt!==37.5?' for '+cnt+' hours a week':'');
var cards='<div class="grid" style="margin-top:14px"><div class="card"><div class="k">Minimum for this job</div><div class="v">'+gbp(need)+'</div></div>'+
'<div class="card"><div class="k">'+(ok?'Above the minimum by':'Short by')+'</div><div class="v">'+gbp(Math.abs(counted-need))+'</div></div></div>';
var msg='<p><b>'+(ok?'This salary meets the minimum.':'This salary is below the minimum.')+'</b> The higher requirement here is '+why+'. Going rate for '+e(r[0])+': '+gbp(r[1])+' a year for 37.5 hours.'+
(h>48?' Only pay for the first 48 hours a week counts, so '+gbp(counted)+' of the salary is counted.':'')+'</p>';
if(s==='new')msg+='<p class="note">This rate is limited to a total stay of 4 years on the Skilled Worker and Graduate routes.</p>';
if(s==='isl')msg+='<p class="note">Check that the occupation code is on the current immigration salary list.</p>';
o.innerHTML=cards+msg;}
function e(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
f.addEventListener('input',go);f.addEventListener('change',go);go();})();
</script>""" % (json.dumps(d, separators=(",", ":")), GENERAL, FLOOR, PHD_OTHER)


def rate_table(rows, link=True):
    def c(v):
        return gbp(v[0]) if v else "–"
    def code(r):
        return f'<a href="{IDX}{r["code"]}/">{r["code"]}</a>' if link else r["code"]
    body = "".join(f'<tr><td>{code(r)}</td><td>{e(r["title"])}</td><td class="num">{c(r["rate"])}</td>'
                   f'<td class="num">{c(r["p70"])}</td><td>{"Yes" if r["phd"] else "No"}</td></tr>' for r in rows)
    return ('<div class="tablewrap"><table><thead><tr><th>Code</th><th>Occupation</th><th class="num">Going rate</th><th class="num">70% rate</th><th>PhD discount</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def build(pages, page, intro, human, DATA):
    p = DATA / "uk-going-rates" / "latest.json"
    if not p.exists():
        return
    d = json.loads(p.read_text())
    rows = sorted(d["rqf6"], key=lambda r: r["code"])
    src = (f'<p class="note">Going rates from <a href="{d["source"]}" rel="noopener">Immigration Rules Appendix Skilled Occupations</a>, '
           f'last updated by the Home Office on {human(d["updated"])} and checked weekly. Salary rules from '
           + ", ".join(f'<a href="{u}" rel="noopener">{t}</a>' for u, t in RULES) + f", checked {human(CHECKED)}. "
           "This is an estimate, not legal advice: your sponsor assigns the occupation code and the Home Office decides.</p>")
    crumbs = [("/", "VisaTide"), ("/uk/sponsor-register/", "UK"), (URL, "Salary calculator")]
    guide = f"""<h2>How the salary rules work</h2>
<p>For most Skilled Worker applications the job must pay at least <b>{gbp(GENERAL)} a year or the going rate for its occupation code, whichever is higher</b>. The going rate is set for each code in the Immigration Rules, based on a 37.5-hour week.</p>
<h3>When you can be paid less</h3>
<div class="tablewrap"><table><thead><tr><th>Situation</th><th class="num">Share of going rate</th><th class="num">At least</th></tr></thead><tbody>
<tr><td>Standard</td><td class="num">100%</td><td class="num">{gbp(GENERAL)}</td></tr>
<tr><td>Under 26, on a Student or Graduate visa (or held one in the last 2 years), working towards a regulated qualification or chartered status, or a postdoc in codes 2111–2119, 2162 or 2311</td><td class="num">70%</td><td class="num">{gbp(FLOOR)}</td></tr>
<tr><td>Relevant PhD in a STEM subject</td><td class="num">80%</td><td class="num">{gbp(FLOOR)}</td></tr>
<tr><td>Relevant PhD in another subject</td><td class="num">90%</td><td class="num">{gbp(PHD_OTHER)}</td></tr>
<tr><td>Job on the immigration salary list</td><td class="num">100%</td><td class="num">{gbp(FLOOR)}</td></tr>
</tbody></table></div>
<p>The 70% rate can be used only while your total stay on the Skilled Worker and Graduate routes is 4 years or less. The PhD discounts apply only to occupation codes marked as eligible, and the PhD must be relevant to the job.</p>
<h3>Hours, and what counts as salary</h3>
<p>The going rate is pro-rated for the hours you work: a 40-hour job needs 40/37.5 of the going rate. The {gbp(GENERAL)} and {gbp(FLOOR)} thresholds are not pro-rated, and only pay for up to 48 hours a week counts. Salary means guaranteed basic gross pay; allowances, overtime and bonuses are left out.</p>
<h3>Who these rates are for</h3>
<p>The calculator uses the going rates for the {len(rows)} graduate-level (RQF 6 and above) occupation codes that new applicants can be sponsored for since 22 July 2025. Different rules apply to health and education jobs on national pay scales, and to workers whose first certificate of sponsorship was issued before 22 July 2025 or before 4 April 2024. Check those on GOV.UK.</p>"""
    body = intro("UK Skilled Worker visa salary calculator",
                 "Check whether a job offer meets the Skilled Worker salary rules: the going rate for its occupation code, the discounts you may qualify for, and the hours you work.", crumbs[:2])
    body += f"""<section><div class="wrap">{form(rows, "2134")}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">{guide}</div>
<h2>Going rates by occupation code</h2><p class="sub">Annual going rate for a 37.5-hour week, and the 70% rate. Select a code for its page.</p>
{rate_table(rows)}{src}
<p>Need a sponsor? <a href="/uk/sponsor-register/">Search the register of licensed sponsors</a>. New to the rules? Read <a href="/guides/uk-skilled-worker-salary-threshold/">the Skilled Worker salary threshold explained</a>.</p></div></section>{script(rows)}"""
    pages[URL] = page(URL, "Skilled Worker Visa Salary Calculator 2026: going rates by occupation code | VisaTide",
                      f"Check a UK Skilled Worker salary against the {gbp(GENERAL)} threshold and the going rate for your occupation code, with the under-26, graduate and PhD discounts.", body, "sal")

    idx = intro("Skilled Worker going rates by occupation code",
                f"The going rate for each of the {len(rows)} occupation codes open to new Skilled Worker applicants, from the Immigration Rules.", crumbs[:2] + [(IDX, "Going rates")])
    MAJOR = {"1": "Managers, directors and senior officials", "2": "Professional occupations", "3": "Associate professional occupations",
             "4": "Administrative and secretarial", "5": "Skilled trades", "6": "Caring, leisure and other service",
             "7": "Sales and customer service", "8": "Process, plant and machine operatives", "9": "Elementary occupations"}
    by_rate = sorted(rows, key=lambda r: r["rate"][0])
    med = by_rate[len(by_rate) // 2]["rate"][0]
    below = [r for r in rows if r["rate"][0] < GENERAL]
    groups = {}
    for r in rows:
        groups.setdefault(r["code"][0], []).append(r)
    grows = "".join(f'<tr><td>{g} {e(MAJOR.get(g, ""))}</td><td class="num">{len(rs)}</td><td class="num">{gbp(min(x["rate"][0] for x in rs))}</td><td class="num">{gbp(max(x["rate"][0] for x in rs))}</td></tr>'
                    for g, rs in sorted(groups.items()))
    hi, lo = by_rate[-1], by_rate[0]
    expl = f"""<div class="prose"><h2>What the going rate is</h2>
<p>Every occupation code open to the Skilled Worker visa has a going rate in the Immigration Rules: the annual salary a job in that code must pay, for a 37.5-hour week. For most applicants the job must pay <b>the going rate or {gbp(GENERAL)}, whichever is higher</b>. Some applicants can be paid 70%, 80% or 90% of the going rate, with lower minimums; our <a href="{URL}">salary calculator</a> applies those rules and pro-rates the going rate for other weekly hours.</p>
<h2>The going rates at a glance</h2>
<ul>
<li>The highest going rate is {gbp(hi["rate"][0])}, for <a href="{IDX}{hi["code"]}/">{hi["code"]} {e(hi["title"])}</a>; the lowest is {gbp(lo["rate"][0])}, shared by {sum(1 for r in rows if r["rate"][0] == lo["rate"][0])} codes.</li>
<li>The median going rate across the {len(rows)} codes is {gbp(med)}.</li>
<li>For {len(below)} of the {len(rows)} codes the going rate is below {gbp(GENERAL)}, so for a standard applicant in those jobs the general threshold, not the going rate, sets the minimum salary.</li>
</ul>
<h2>Going rates by occupation group</h2>
<p>The first digit of the code is the major group of the UK Standard Occupational Classification (SOC 2020).</p></div>
<div class="tablewrap"><table><thead><tr><th>Major group</th><th class="num">Codes</th><th class="num">Lowest going rate</th><th class="num">Highest going rate</th></tr></thead><tbody>{grows}</tbody></table></div>
<h2>Every occupation code</h2>"""
    idx += f"""<section><div class="wrap"><p><a class="btnlink" href="{URL}">Check a salary</a></p>{expl}{rate_table(rows)}{src}</div></section>"""
    pages[IDX] = page(IDX, "Skilled Worker going rates 2026: every occupation code | VisaTide",
                      "Annual going rates, 70% rates and PhD eligibility for every Skilled Worker occupation code open to new applicants.", idx, "sal")

    HOURS = (30, 35, 37.5, 40, 45, 48)
    ranked = sorted(rows, key=lambda r: -r["rate"][0])
    median = sorted(r["rate"][0] for r in rows)[len(rows) // 2]

    def need(base, floor, h):
        """Minimum annual pay for h hours a week: the going rate is pro-rated, the threshold is not."""
        return max(floor, round(base * min(h, 48) / 37.5))

    for r in rows:
        u = f"{IDX}{r['code']}/"
        rate, code, title = r["rate"][0], r["code"], r["title"]
        ex = ", ".join(e(x) for x in r["examples"][:8])
        std = max(GENERAL, rate)
        lines = [("Going rate (37.5 hours a week)", f'{gbp(rate)} a year (£{r["rate"][1]:.2f} an hour)'),
                 ("Minimum for most applicants", gbp(std)),
                 ("70% rate (under 26, graduates, training)", gbp(r["p70"][0]) if r["p70"] else "Not available"),
                 ("STEM PhD rate (80%)", gbp(r["p80"][0]) if r["p80"] else "Not available"),
                 ("Non-STEM PhD rate (90%)", gbp(r["p90"][0]) if r["p90"] else "Not available")]
        dl = "".join(f"<tr><td>{a}</td><td class=\"num\"><b>{b}</b></td></tr>" for a, b in lines)

        # the answer in words: which of the two tests decides for this code
        if rate > GENERAL:
            why = (f"The going rate for this code, {gbp(rate)}, is higher than the general {gbp(GENERAL)} threshold, so the going rate decides: "
                   f"a full-time job of 37.5 hours a week must pay at least <b>{gbp(rate)} a year</b>, about {gbp(rate / 12)} a month before tax.")
        elif rate == GENERAL:
            why = f"The going rate for this code equals the general threshold, so a full-time job must pay at least <b>{gbp(GENERAL)} a year</b>."
        else:
            why = (f"The going rate for this code, {gbp(rate)}, is lower than the general {gbp(GENERAL)} threshold, so the threshold decides: "
                   f"the job must pay at least <b>{gbp(GENERAL)} a year</b>, about {gbp(GENERAL / 12)} a month before tax, whatever the hours.")
        low = ""
        if r["p70"]:
            n70 = max(FLOOR, r["p70"][0])
            low = (f"<p>If you are under 26, on a Student or Graduate visa, or in one of the other groups that qualify for the 70% rate, the minimum falls to <b>{gbp(n70)}</b>"
                   + (f": 70% of the going rate would be {gbp(r['p70'][0])}, but pay can never go below {gbp(FLOOR)}." if r["p70"][0] < FLOOR else ".") + "</p>")
        phd = ("A relevant PhD lowers the minimum for this code: " + " and ".join(
            x for x in (f"{gbp(max(FLOOR, r['p80'][0]))} with a STEM PhD" if r["p80"] else "", f"{gbp(max(PHD_OTHER, r['p90'][0]))} with a PhD in another subject" if r["p90"] else "") if x) + "."
               ) if r["phd"] and (r["p80"] or r["p90"]) else "This code is not eligible for the PhD discounts."

        hrs = "".join(
            f'<tr><td>{h:g} hours</td><td class="num">{gbp(need(rate, GENERAL, h))}</td>'
            + (f'<td class="num">{gbp(need(r["p70"][0], FLOOR, h))}</td>' if r["p70"] else '<td class="num">–</td>') + "</tr>" for h in HOURS)
        titles = "".join(f"<li>{e(x)}</li>" for x in r["examples"])
        pos = ranked.index(r) + 1
        vs = "above" if rate > median else "below" if rate < median else "equal to"
        group = [x for x in rows if x["code"][:2] == code[:2] and x is not r]
        rel = "".join(f'<tr><td><a href="{IDX}{x["code"]}/">{x["code"]}</a></td><td>{e(x["title"])}</td><td class="num">{gbp(x["rate"][0])}</td></tr>' for x in group)
        related = (f'<h2>Related occupation codes</h2><p class="sub">Other codes in group {code[:2]} open to new Skilled Worker applicants.</p>'
                   f'<div class="tablewrap"><table><thead><tr><th>Code</th><th>Occupation</th><th class="num">Going rate</th></tr></thead><tbody>{rel}</tbody></table></div>') if group else ""

        body = intro(f"SOC {code} {title}: Skilled Worker going rate",
                     f"Skilled Worker salary requirements for occupation code {code}. Example job titles: {ex}.", crumbs[:2] + [(IDX, "Going rates"), (u, code)])
        body += f"""<section><div class="wrap"><div class="tablewrap"><table><tbody>{dl}</tbody></table></div>
<div class="prose"><h2>What a job in SOC {code} must pay</h2>
<p>{why}</p>{low}<p>{phd}</p>
<h2>Minimum salary by weekly hours</h2>
<p>The going rate is set for 37.5 hours a week and scales with the hours in the contract. The {gbp(GENERAL)} and {gbp(FLOOR)} thresholds do not scale, and pay for hours above 48 a week does not count.</p></div>
<div class="tablewrap"><table><thead><tr><th>Contract hours a week</th><th class="num">Standard minimum</th><th class="num">With the 70% rate</th></tr></thead><tbody>{hrs}</tbody></table></div>
<h2>Check a salary for {code}</h2>{form(rows, code)}
<div class="prose"><h2>Job titles in SOC {code}</h2>
<p>The Immigration Rules list these example job titles under code {code}. The sponsor chooses the code from what the job involves, not from its title, so a job with a different title can still belong here.</p>
<ul>{titles}</ul>
<h2>How {code} compares</h2>
<p>At {gbp(rate)}, this is the {ordinal(pos)} highest going rate of the {len(rows)} occupation codes open to new applicants, {vs} the median of {gbp(median)}.</p></div>
{related}
<p class="note">The standard minimum is the higher of {gbp(GENERAL)} and the going rate. <a href="{URL}">How the salary rules work</a></p>
{src}<p><a href="{IDX}">All occupation codes</a> · <a href="/uk/sponsor-register/">Find a licensed sponsor</a></p></div></section>{script(rows)}"""
        pages[u] = page(u, f"SOC {code} {title}: going rate {gbp(rate)} | VisaTide",
                        f"Skilled Worker visa going rate for occupation code {code} ({title}): {gbp(rate)} a year, with the discounted rates and a salary checker.", body, "sal")
