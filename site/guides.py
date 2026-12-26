"""Explainer guides: /guides/ and /guides/<slug>/.

A guide body may hold placeholders filled from the site's own data at build time, so the numbers in
a guide always match the data pages:
  <!--VB:F4-->        current Visa Bulletin dates (final action and filing) for the listed categories
  <!--VB:EB2,EB3-->
  <!--EE:2026-->      Express Entry draws of that year, by category
"""
import csv
import json
import re
import statistics
from datetime import datetime
from html import escape as e
from pathlib import Path

REVIEWED = "2026-12-07"
DATA = Path(__file__).resolve().parent.parent / "data"
CNAMES = [("all", "All chargeability areas"), ("china", "China (mainland born)"), ("india", "India"),
          ("mexico", "Mexico"), ("philippines", "Philippines")]
EE_NAMES = {"general": "All programs", "cec": "Canadian Experience Class", "pnp": "Provincial Nominee Program",
            "french": "French proficiency", "healthcare": "Healthcare and social services", "trades": "Trades",
            "stem": "STEM", "transport": "Transport", "senior-managers": "Senior managers",
            "physicians": "Physicians with Canadian experience", "military": "Military recruits",
            "researchers": "Researchers", "education": "Education", "agriculture": "Agriculture", "fsw": "Federal Skilled Worker"}


def _d(v):
    if v in ("C", "U") or not v:
        return {"C": "Current", "U": "Unavailable"}.get(v, "–")
    try:
        return datetime.strptime(v, "%Y-%m-%d").strftime("%-d %b %Y")
    except ValueError:
        return e(v)


def _vb_table(cats):
    files = sorted((DATA / "us-visa-bulletin").glob("*.json"))
    if not files:
        return ""
    doc = json.loads(files[-1].read_text())
    month = datetime.strptime(doc["month"], "%Y-%m").strftime("%B %Y")
    head = "".join(f"<th>{e(c)}</th>" for c in cats)
    out = []
    for chart, label in (("final_action", "Final action dates"), ("filing", "Dates for filing")):
        rows = ""
        for key, name in CNAMES:
            cells = ""
            for c in cats:
                grp = "family" if c.startswith("F") else "employment"
                cells += f'<td class="num">{_d(doc[chart][grp].get(c, {}).get(key))}</td>'
            rows += f"<tr><td>{e(name)}</td>{cells}</tr>"
        out.append(f'<h3>{label}, {month} Visa Bulletin</h3><div class="tablewrap"><table><thead><tr><th>Chargeability</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
    return "".join(out) + '<p class="note">Updated automatically from the latest Visa Bulletin on VisaTide.</p>'


def _ym(months):
    y, m = divmod(months, 12)
    parts = ([f"{y} year" + ("s" if y != 1 else "")] if y else []) + ([f"{m} month" + ("s" if m != 1 else "")] if m else [])
    return " ".join(parts) or "less than a month"


def _vb_wait(cats):
    """How long ago the people being approved now filed: bulletin month minus the final action date."""
    files = sorted((DATA / "us-visa-bulletin").glob("*.json"))
    if not files:
        return ""
    doc = json.loads(files[-1].read_text())
    ref = datetime.strptime(doc["month"] + "-01", "%Y-%m-%d")
    mname = ref.strftime("%B %Y")
    rows = ""
    for key, name in CNAMES:
        for c in cats:
            grp = "family" if c.startswith("F") else "employment"
            v = doc["final_action"][grp].get(c, {}).get(key)
            try:
                d = datetime.strptime(v, "%Y-%m-%d")
            except (TypeError, ValueError):
                continue
            months = (ref.year - d.year) * 12 + ref.month - d.month - (1 if ref.day < d.day else 0)
            rows += f'<tr><td>{e(name)}</td><td class="num">{_d(v)}</td><td class="num">{_ym(months)}</td></tr>'
    if not rows:
        return ""
    return (f'<div class="tablewrap"><table><thead><tr><th>Chargeability</th><th>Final action date</th><th>Filed this long before {mname}</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="note">From the {mname} Visa Bulletin. Updated automatically each month.</p>')


def _ee_table(year):
    path = DATA / "ca-express-entry" / "draws.csv"
    if not path.exists():
        return ""
    rows = [r for r in csv.DictReader(path.open()) if r["date"].startswith(year) and r["crs_cutoff"]]
    by = {}
    for r in rows:
        by.setdefault(r["category"], []).append(r)
    order = sorted(by.items(), key=lambda kv: -sum(int(x["invitations"] or 0) for x in kv[1]))
    body = ""
    for cat, rs in order:
        crs = [int(x["crs_cutoff"]) for x in rs]
        inv = sum(int(x["invitations"] or 0) for x in rs)
        last = max(x["date"] for x in rs)
        body += (f'<tr><td>{e(EE_NAMES.get(cat, cat))}</td><td class="num">{len(rs)}</td><td class="num">{inv:,}</td>'
                 f'<td class="num">{min(crs)}</td><td class="num">{int(statistics.median(crs))}</td><td class="num">{max(crs)}</td><td class="num">{_d(last)}</td></tr>')
    total = sum(int(x["invitations"] or 0) for x in rows)
    return (f'<div class="tablewrap"><table><thead><tr><th>Draw type</th><th>Draws</th><th>Invitations</th><th>Lowest CRS</th>'
            f'<th>Median CRS</th><th>Highest CRS</th><th>Latest draw</th></tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="note">{len(rows)} draws and {total:,} invitations in {year} up to {_d(max(r["date"] for r in rows))}, '
            f'from IRCC’s rounds of invitations. Updated automatically.</p>')


_ROUTES = {}


def _routes():
    """{route: number of organisations} and the total, from the latest sponsor register."""
    if not _ROUTES:
        import uk_sponsors
        orgs, _ = uk_sponsors.load(DATA)
        for o in orgs:
            for r in o["routes"]:
                _ROUTES[r] = _ROUTES.get(r, 0) + 1
        _ROUTES["*"] = len(orgs)
    return _ROUTES


def _route_count(route):
    n, sw, tot = _routes().get(route, 0), _routes().get("Skilled Worker", 0), _routes()["*"]
    ver = json.loads((DATA / "uk-sponsors" / "state.json").read_text())["version"]
    return (f"<p>On the Home Office register dated {_d(ver)}, <b>{n:,}</b> of {tot:,} licensed organisations hold a {e(route)} licence. "
            f"The Skilled Worker route has {sw:,}, or about {sw // max(n, 1):,} for every {e(route)} sponsor.</p>")


def fill(body):
    body = re.sub(r"<!--ROUTE:([^>]+?)-->", lambda m: _route_count(m.group(1)), body)
    body = body.replace("<!--ROUTEROW-->", f'<tr><td>Licensed organisations</td><td>{_routes().get("Scale-up", 0):,}</td><td>{_routes().get("Skilled Worker", 0):,}</td></tr>') if "<!--ROUTEROW-->" in body else body
    body = re.sub(r"<!--VB:([A-Z0-9,]+)-->", lambda m: _vb_table(m.group(1).split(",")), body)
    body = re.sub(r"<!--VBWAIT:([A-Z0-9,]+)-->", lambda m: _vb_wait(m.group(1).split(",")), body)
    return re.sub(r"<!--EE:(\d{4})-->", lambda m: _ee_table(m.group(1)), body)

GUIDES = [
    {
        "slug": "how-to-read-the-visa-bulletin",
        "title": "How to read the Visa Bulletin: priority dates, final action and filing charts",
        "short": "Reading the Visa Bulletin",
        "desc": "What the monthly U.S. Visa Bulletin shows, how to find your priority date and chargeability country, what “C” and “U” mean, and which chart USCIS lets you use.",
        "tool": ("/us/visa-bulletin/", "See this month’s Visa Bulletin"),
        "body": """
<p>Every month the U.S. Department of State publishes the Visa Bulletin. It tells immigrants waiting for a family- or employment-based green card whether their place in line has been reached. There are more applicants than visas in most categories, so the bulletin works like a “now serving” board.</p>
<h2>Your place in line: the priority date</h2>
<p>Your priority date is usually the date your petition or labor certification was filed: the I-130 filing date for family cases, and for most employment cases the date the PERM labor certification was filed (or the I-140 filing date when no labor certification is needed). You can find it on your I-797 receipt or approval notice.</p>
<h2>Your category and your country</h2>
<p>Find the row for your preference category, for example F2A (spouses and children of permanent residents) or EB-2 (advanced degree professionals), and the column for your country of chargeability. That is normally your country of birth, not your citizenship. Most countries use the “All chargeability areas” column; China, India, Mexico and the Philippines often have their own columns because demand from those countries is high.</p>
<h2>What the cell means</h2>
<ul><li><b>A date:</b> applicants with a priority date earlier than that date can move forward.</li>
<li><b>C (current):</b> everyone in that category and country can move forward, whatever their priority date.</li>
<li><b>U (unavailable):</b> no visas can be issued in that category this month.</li></ul>
<h2>Two charts: final action and dates for filing</h2>
<p>The bulletin has two charts for each group of categories.</p>
<ul><li><b>Final Action Dates</b> decide when a green card or immigrant visa can actually be approved.</li>
<li><b>Dates for Filing</b> are usually later dates that let you submit your paperwork earlier: to the National Visa Center if you are abroad, or Form I-485 if you are in the United States.</li></ul>
<p>If you are applying inside the United States, USCIS announces each month which of the two charts it will accept for adjustment of status. Check the USCIS “Adjustment of Status Filing Charts from the Visa Bulletin” page for the month before you file.</p>
<h2>Why dates move backwards</h2>
<p>Dates can advance, stay the same or retrogress (move back) when demand is higher than the visas left for the fiscal year, which starts on October 1. Retrogression is common late in the fiscal year and in high-demand categories, so a date that was current one month may not be the next.</p>
<h2>A quick example</h2>
<p>Suppose your EB-2 priority date is 1 March 2013, you were born in India, and the EB-2 India final action date this month is 1 November 2013. Your date is earlier than the cutoff, so your case can be approved if everything else is in order. If the cutoff were 1 January 2013, you would keep waiting.</p>
""",
        "sources": [("U.S. Department of State: Visa Bulletin", "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html"),
                    ("USCIS: Adjustment of Status Filing Charts", "https://www.uscis.gov/green-card/green-card-processes-and-procedures/visa-availability-priority-dates/adjustment-of-status-filing-charts-from-the-visa-bulletin")],
    },
    {
        "slug": "f3-visa-married-children-of-us-citizens",
        "title": "F-3 visa: green cards for married sons and daughters of U.S. citizens",
        "short": "The F-3 visa",
        "desc": "Who qualifies for the F-3 family preference category, how many visas exist each year, why the wait is so long, what happens on marriage or divorce, and how to track your priority date.",
        "tool": ("/us/visa-bulletin/f3/", "See this month’s F-3 dates"),
        "body": """
<p>F-3 is the family preference category for a <b>married son or daughter of a U.S. citizen</b>. The citizen parent files a petition, and the married child can bring a spouse and unmarried children under 21 along on the same case. It leads to a green card, not a temporary visa, but the wait is measured in years because the number of visas is capped.</p>
<h2>Who qualifies</h2>
<ul><li><b>The petitioner</b> is a U.S. citizen parent. A green card holder cannot use this category: lawful permanent residents can only petition for unmarried children.</li>
<li><b>The beneficiary</b> is that parent’s son or daughter who is married. Stepchildren and adopted children qualify only if the relationship meets the immigration law’s definition of “child”.</li>
<li><b>Family members:</b> the beneficiary’s spouse and unmarried children under 21 get the same status and place in line as derivatives. They do not need petitions of their own.</li></ul>
<h2>How many visas there are</h2>
<p>The law sets aside 23,400 F-3 visas a year, plus any numbers not used by the F-1 and F-2 categories. That cap covers principals and their family members together. On top of it, no single country may receive more than 7% of all family and employment preference visas in a year. That is why applicants born in Mexico and the Philippines have much older cut-off dates than everyone else.</p>
<h2>The steps</h2>
<ol><li><b>Form I-130.</b> The citizen parent files it with USCIS. The date USCIS receives it becomes the <b>priority date</b>, your place in line.</li>
<li><b>Wait for the priority date to become current.</b> Each month the Visa Bulletin publishes an F-3 cut-off date for each chargeability country. Your case moves forward only when your priority date is earlier than that date.</li>
<li><b>National Visa Center and consulate.</b> Most F-3 applicants live abroad. The case moves to the National Visa Center, which collects fees, the DS-260 application and civil documents, then schedules an interview at a U.S. embassy or consulate.</li>
<li><b>Affidavit of support.</b> The parent files Form I-864 promising to support the family. If the parent’s income is too low, a joint sponsor can add one.</li>
<li><b>Adjustment of status.</b> A beneficiary already living in the U.S. in lawful status may be able to file Form I-485 instead, once the date is current under the chart USCIS allows that month.</li></ol>
<h2>When the category changes</h2>
<ul><li><b>An F-1 beneficiary who marries</b> moves automatically to F-3 and keeps the original priority date.</li>
<li><b>An F-3 beneficiary whose marriage legally ends</b> moves back to F-1 if over 21, again keeping the priority date. F-1 dates are usually several years more advanced, so this can shorten the wait.</li>
<li><b>If the parent was a green card holder</b> when the child married, the F-2B petition does not convert: a permanent resident cannot sponsor a married child. A parent who later naturalizes must file a new petition.</li></ul>
<h2>Children who turn 21</h2>
<p>A derivative child must still be under 21 when the family immigrates. The Child Status Protection Act can freeze a child’s age for the time the petition was pending, but in a category with a decade-long wait many children age out. Ask an immigration attorney early if a child is close to 21.</p>
<h2>How to track your place in line</h2>
<p>Find your priority date on the I-130 receipt notice, then compare it with the F-3 date for your country of birth in the current Visa Bulletin. Our <a href="/us/visa-bulletin/f3/">F-3 page</a> shows this month’s final action and filing dates for every chargeability area and keeps the monthly history, so you can see how fast the line moves.</p>
""",
        "sources": [("U.S. Department of State: Visa Bulletin for July 2026 (statutory numbers)", "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin/2026/visa-bulletin-for-july-2026.html"),
                    ("Foreign Affairs Manual 9 FAM 503.4: family-sponsored preferences", "https://fam.state.gov/fam/09FAM/09FAM050304.html"),
                    ("8 CFR 204.2(i): automatic conversion of preference classification", "https://www.ecfr.gov/current/title-8/chapter-I/subchapter-B/part-204/subpart-A/section-204.2"),
                    ("USCIS: Form I-130, Petition for Alien Relative", "https://www.uscis.gov/i-130"),
                    ("USCIS: Form I-864, Affidavit of Support", "https://www.uscis.gov/i-864")],
    },
    {
        "slug": "uk-sponsor-register-explained",
        "title": "The UK register of licensed sponsors explained: ratings, routes and removals",
        "short": "UK sponsor register explained",
        "desc": "What the Home Office register of licensed sponsors is, what A and B ratings and the different routes mean, why sponsors disappear, and how to use it in a job search.",
        "tool": ("/uk/sponsor-register/", "Search the UK sponsor register"),
        "body": """
<p>To employ most overseas workers, a UK organisation needs a sponsor licence from the Home Office. The Home Office publishes every organisation that holds a worker licence in the Register of licensed sponsors: workers, on GOV.UK. It is updated on working days.</p>
<h2>What each entry shows</h2>
<ul><li><b>Organisation name</b> as licensed, which may be a legal or trading name.</li>
<li><b>Town or city</b> and county of the organisation’s address.</li>
<li><b>Type and rating:</b> whether the licence is for workers or temporary workers, and its rating.</li>
<li><b>Route:</b> the visa routes the organisation can sponsor, such as Skilled Worker, Global Business Mobility or Scale-up.</li></ul>
<h2>A and B ratings</h2>
<p>Most sponsors have an A rating. The Home Office can downgrade a sponsor to a B rating when it finds that the organisation is not meeting its duties, for example after a compliance visit. A B-rated sponsor works under an action plan and usually cannot assign new certificates of sponsorship until it is back to an A rating or its licence ends.</p>
<h2>Why a sponsor disappears from the register</h2>
<p>An organisation can leave the register because its licence was revoked, because it surrendered or did not renew the licence, or because it changed its name or merged. The register itself does not say which. A removal does not by itself tell you why it happened.</p>
<h2>Using the register in a job search</h2>
<ul><li>Search the employer’s name and also its likely legal name; brand names and legal names often differ.</li>
<li>Check that the route you need, usually Skilled Worker, appears on the entry.</li>
<li>Being on the register means an employer can sponsor, not that it will sponsor you or that it has a vacancy. The role, salary and other visa rules still have to be met.</li>
<li>Be wary of anyone offering to sell a certificate of sponsorship or a job. Sponsors are not allowed to charge workers for sponsorship costs.</li></ul>
<h2>How VisaTide tracks it</h2>
<p>VisaTide downloads the register every working day and compares it with the previous version, so you can see which organisations were added, removed or changed rating. Our lists start on the day tracking began; always confirm an entry on the current GOV.UK register.</p>
""",
        "sources": [("GOV.UK: Register of licensed sponsors: workers", "https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers"),
                    ("GOV.UK: Workers and temporary workers: guidance for sponsors", "https://www.gov.uk/government/collections/sponsorship-information-for-employers-and-educators")],
    },
    {
        "slug": "find-a-uk-visa-sponsor",
        "title": "How to find a UK visa sponsor and check a job offer",
        "short": "Finding a UK visa sponsor",
        "desc": "A step-by-step way to find employers that can sponsor a Skilled Worker visa, check that an offer meets the salary and job rules, and spot sponsorship scams.",
        "tool": ("/uk/skilled-worker-salary-calculator/", "Check a salary against the Skilled Worker rules"),
        "body": """
<p>Most overseas workers need a Skilled Worker visa to take a job in the UK, and that visa starts with an employer. You must work for a UK employer that the Home Office has approved as a sponsor, in an eligible job, at or above a minimum salary. This guide shows how to check each of those before you spend money on an application.</p>
<h2>1. Make a list of employers that hold a licence</h2>
<p>Every licensed sponsor appears on the Home Office register of licensed sponsors. <a href="/uk/sponsor-register/search/">Search the register</a> by company name, or <a href="/uk/sponsor-register/">browse it by town and route</a> to find employers in your field and area.</p>
<ul><li>Search both the brand name and the legal company name; they are often different.</li>
<li>Check that the entry lists the <b>Skilled Worker</b> route. Some employers are licensed only for other routes.</li>
<li>Note the rating. A B-rated sponsor is working through an action plan and usually cannot assign new certificates of sponsorship.</li></ul>
<p>A licence means an employer <i>can</i> sponsor, not that it will. Apply for roles as you normally would, and say early that you need sponsorship.</p>
<h2>2. Check the job is eligible</h2>
<p>Your employer gives your job an occupation code. For new applicants the job must usually be at graduate level (RQF level 6 or above). Ask the employer which code they plan to use; it decides the going rate for your salary. You can look the code up in our <a href="/uk/going-rates/">list of going rates by occupation code</a>.</p>
<h2>3. Check the salary</h2>
<p>For most applicants the job must pay at least £41,700 a year or the going rate for its occupation code, whichever is higher. Lower rates apply if you are under 26, recently studied in the UK, hold a relevant PhD, or are in professional training. Only guaranteed basic pay counts: allowances, overtime and bonuses do not. <a href="/uk/skilled-worker-salary-calculator/">Check your offer with the salary calculator</a>.</p>
<h2>4. Check the English requirement</h2>
<p>First-time Skilled Worker applications made on or after 8 January 2026 need English at level B2 in reading, writing, speaking and listening. You can usually prove it with an approved test or a qualification taught in English; nationals of majority English-speaking countries do not need to prove it.</p>
<h2>5. The certificate of sponsorship and your application</h2>
<p>Once you accept the offer, the employer assigns you a certificate of sponsorship (CoS): an electronic record with a reference number and the details of the job. You can apply for the visa up to 3 months before the start date on the certificate. GOV.UK says a decision usually takes about 3 weeks from outside the UK and 8 weeks from inside the UK, after you have proved your identity and sent your documents.</p>
<h2>Costs: who pays what</h2>
<p>You normally pay your own visa application fee and the Immigration Health Surcharge for each year of the visa, for yourself and any family members. The employer must pay for its sponsor licence, the certificate of sponsorship and the Immigration Skills Charge. Home Office guidance says a sponsor will normally lose its licence if it tries to recover the certificate fee or the Immigration Skills Charge from a Skilled Worker.</p>
<h2>Warning signs of a scam</h2>
<ul><li>Someone asks you to pay for a job offer or a certificate of sponsorship.</li>
<li>The “employer” is not on the register, or the name on the offer does not match the register entry.</li>
<li>The salary in the offer is below the minimum for the job, or the role does not match your skills.</li>
<li>You are pushed to pay quickly, in cash or cryptocurrency, or through an agent you cannot verify.</li></ul>
<p>If in doubt, contact the employer through the details on its own website, and check the rules on GOV.UK before you pay anything.</p>
""",
        "sources": [("GOV.UK: Skilled Worker visa", "https://www.gov.uk/skilled-worker-visa"),
                    ("GOV.UK: Skilled Worker visa, your job", "https://www.gov.uk/skilled-worker-visa/your-job"),
                    ("GOV.UK: English language requirement levels for immigration applications", "https://www.gov.uk/government/publications/english-language-requirement-levels-for-immigration-applications/english-language-requirement-levels-for-immigration-applications"),
                    ("GOV.UK: Sponsor a worker, sponsor guidance part 2", "https://www.gov.uk/government/publications/workers-and-temporary-workers-guidance-for-sponsors-part-2-sponsor-a-worker"),
                    ("GOV.UK: Register of licensed sponsors: workers", "https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers")],
    },
    {
        "slug": "uscis-processing-times-explained",
        "title": "USCIS processing times explained: what the numbers mean and when to ask about your case",
        "short": "USCIS processing times explained",
        "desc": "How USCIS measures processing times, why its website and its monthly data show different numbers, how the case inquiry date works, and how to read the backlog.",
        "tool": ("/us/uscis/monthly/", "See USCIS processing times and backlog by form"),
        "body": """
<p>USCIS publishes two kinds of timing data, and they answer different questions. The processing times page tells you how long most recent cases took. The monthly application data shows how many cases came in, how many were decided, how many are still waiting, and the average time to a decision. Used together they tell you where your case stands and whether the line is getting longer.</p>
<h2>The processing times page: the 80% figure</h2>
<p>For most forms, the USCIS processing times page shows how long it took to complete 80% of the cases it decided over the last six months. Each case is measured from the day USCIS received it to the day it was approved or denied. If 800 of 1,000 citizenship applications were finished within two months, the page shows two months.</p>
<p>Three things follow from that:</p>
<ul><li>One case in five takes longer than the figure shown, so passing it is not unusual on its own.</li>
<li>The figure looks back over six months, so it reacts slowly when an office speeds up or slows down.</li>
<li>Times are given by form, category and office or service center, so always look up your own combination.</li></ul>
<p>Two petitions, Form I-129 and Form I-129CW, still use an older “cycle time” method that estimates how many months of pending cases are waiting.</p>
<h2>When you can ask about your case</h2>
<p>The processing times page also gives a <b>case inquiry date</b>: the earliest date you can contact USCIS about a case that has not been decided. USCIS bases it on the time it took to complete 93% of cases, not 80%. Enter your form, office and receipt date on the page to get your date. Before that date USCIS treats the case as within normal processing times.</p>
<h2>The monthly data: averages and backlog</h2>
<p>USCIS also reports monthly figures for its main forms: applications received, approvals, denials, cases pending at the end of the month, and the average processing time in months. VisaTide collects these every month and keeps the history.</p>
<ul><li><b>Pending</b> is the backlog. If receipts are higher than decisions month after month, the backlog grows and waits usually get longer later.</li>
<li><b>Pending over 6 months</b> shows how much of the line is already old.</li>
<li><b>Average processing time</b> is an average, not the 80% figure, and covers a different period, so it will not match the number on the processing times page. Compare it with earlier months of the same data instead.</li></ul>
<h2>How to use both</h2>
<ol><li>Find your form on the processing times page and note the 80% time and your case inquiry date.</li>
<li>Check the monthly trend for your form: is the average time rising or falling, and is the pending count growing?</li>
<li>If your case passes the inquiry date, use the USCIS case inquiry tool. Keep your receipt notice (Form I-797C) and receipt number to hand.</li></ol>
<p>Neither number can tell you when your own case will be decided. Requests for evidence, interviews, background checks and transfers between offices all add time to individual cases.</p>
""",
        "sources": [("USCIS: Check case processing times", "https://egov.uscis.gov/processing-times/"),
                    ("USCIS: More information about processing times", "https://egov.uscis.gov/processing-times/more-info"),
                    ("USCIS: Immigration and citizenship data", "https://www.uscis.gov/tools/reports-and-studies/immigration-and-citizenship-data")],
    },
    {
        "slug": "f4-visa-siblings-of-us-citizens",
        "title": "F-4 visa: green cards for brothers and sisters of U.S. citizens",
        "short": "The F-4 visa",
        "desc": "Who can sponsor a brother or sister, how the F-4 annual limit and per-country cap work, current F-4 cut-off dates by country, the steps from I-130 to interview, and what happens to spouses and children.",
        "tool": ("/us/visa-bulletin/f4/", "See this month’s F-4 dates"),
        "body": """
<p>F-4 is the family preference category for <b>brothers and sisters of adult U.S. citizens</b>. It leads to a green card, and the sibling’s spouse and unmarried children under 21 can come on the same case. It is also the slowest family category: for most countries the line is well over a decade long, and for some it is more than twenty years.</p>
<h2>Who can sponsor and who qualifies</h2>
<ul><li><b>The petitioner</b> must be a U.S. citizen aged 21 or older. Green card holders cannot sponsor siblings at all.</li>
<li><b>The beneficiary</b> must be the citizen’s brother or sister, which in immigration law means you both qualified as the “child” of at least one common parent. Full siblings qualify; half-siblings qualify through the shared parent; step-siblings qualify only if the step-relationship was created before each of you turned 18. Adoption has its own rules, and siblings related only through adoption may not qualify.</li>
<li><b>Derivatives:</b> the beneficiary’s spouse and unmarried children under 21 share the same priority date and do not need their own petitions.</li></ul>
<h2>How many visas there are</h2>
<p>The law allows 65,000 F-4 visas a year, plus any numbers left unused by the higher family categories (F-1 to F-3). Spouses and children count against the same total. No single country may receive more than 7% of all family and employment preference visas in a year, so countries with heavy demand get their own, older cut-off dates. In recent years India, Mexico and the Philippines have had separate F-4 dates.</p>
<h2>Where the line stands now</h2>
<p>A case can be approved when the beneficiary’s priority date is earlier than the final action date for their country of chargeability (normally the country of birth). The dates for filing let you start the National Visa Center paperwork, or an I-485 if USCIS accepts that chart this month.</p>
<!--VB:F4-->
<p>Read the dates as “now serving”: someone whose I-130 was filed on the cut-off date has been waiting since then. For applicants charged to Mexico, that is more than two decades.</p>
<h2>How long is the F-4 wait?</h2>
<p>There is no official processing time for F-4: the wait is set by the queue, not by how fast USCIS works. The closest measure is how long ago the people who can be approved this month filed their I-130:</p>
<!--VBWAIT:F4-->
<p>This is the age of the queue, not a forecast. The dates do not move one month per month: they can stand still for months, jump forward, or move backward (retrogress) when demand outruns the annual limit. So use the table as a rough guide to the scale of the wait, not as a date to plan around.</p>
<h2>The steps</h2>
<ol><li><b>Form I-130.</b> The citizen files it with USCIS with proof of citizenship and of the shared parent, usually both birth certificates. The date USCIS receives it is the priority date.</li>
<li><b>Approval and wait.</b> USCIS approval does not move the case forward by itself. It waits at the National Visa Center until the priority date is close to current.</li>
<li><b>National Visa Center.</b> When the dates for filing reach the priority date, NVC invites the family to pay fees and submit the DS-260 for each person and the civil documents.</li>
<li><b>Affidavit of support.</b> The citizen sibling files Form I-864. If their income is below 125% of the poverty guidelines for the household size, a joint sponsor can add one.</li>
<li><b>Interview.</b> When the final action date is reached, the embassy or consulate schedules the interview. Beneficiaries living in the U.S. in lawful status may instead be able to file Form I-485.</li></ol>
<h2>Common questions</h2>
<p><b>Is there an age limit?</b> Only for the U.S. citizen, who must be at least 21 to file. There is no maximum age for the brother or sister: an F-4 beneficiary can be any age. The only other age rule is for derivative children, who must be unmarried and under 21, with the Child Status Protection Act adjustment described below.</p>
<p><b>What if the sibling gets married or divorced?</b> F-4 does not depend on marital status, so marriage or divorce does not change the category. A new spouse can be added as a derivative if the marriage takes place before the beneficiary immigrates.</p>
<p><b>What happens to children who turn 21?</b> Derivative children must be under 21 when they immigrate. The Child Status Protection Act lets a child subtract the time the I-130 was pending at USCIS, but with a wait this long most children who are teenagers at filing will age out. In 2014 the Supreme Court held (Scialabba v. Cuellar de Osorio) that an aged-out F-4 derivative generally cannot carry the original priority date into a new category, so plan for this early.</p>
<p><b>What if the citizen sibling dies?</b> An approved petition is normally revoked when the petitioner dies, but the beneficiary can ask for humanitarian reinstatement, or may be protected under section 204(l) if they were living in the U.S. at the time. Speak to an immigration attorney if this happens.</p>
<p><b>Can the wait be shortened?</b> Not inside F-4. Some families find a faster route through another category, for example employment-based immigration, or a U.S. citizen child over 21 filing for the parent as an immediate relative.</p>
<h2>How to track the case</h2>
<p>An F-4 case has two status checks, one for each stage. While the I-130 is with USCIS, enter the receipt number from the I-797 notice in USCIS Case Status Online. Once the petition is approved and sent to the National Visa Center, the case gets an NVC case number, and its status appears in the State Department’s CEAC status tracker; the same applies to applicants in India, Mexico, the Philippines or anywhere else. Neither tool shows the place in line: that comes only from the priority date and the Visa Bulletin.</p>
<p>Keep the I-797 notices, check the priority date against the F-4 row for the country of chargeability each month, and watch the monthly history on our <a href="/us/visa-bulletin/f4/">F-4 page</a> to see how fast the date moves. Keep the mailing address with USCIS and NVC current: missed NVC letters are a common reason for delays.</p>
""",
        "sources": [("U.S. Department of State: Visa Bulletin", "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html"),
                    ("USCIS: Bringing siblings to live in the United States as permanent residents", "https://www.uscis.gov/family/family-of-us-citizens/bringing-siblings-to-live-in-the-united-states-as-permanent-residents"),
                    ("Foreign Affairs Manual 9 FAM 502.1-1: definition of sibling", "https://fam.state.gov/fam/09FAM/09FAM050201.html"),
                    ("USCIS: Form I-130, Petition for Alien Relative", "https://www.uscis.gov/i-130"),
                    ("USCIS: Child Status Protection Act", "https://www.uscis.gov/green-card/green-card-processes-and-procedures/child-status-protection-act-cspa"),
                    ("USCIS: Case Status Online", "https://egov.uscis.gov/"),
                    ("U.S. Department of State: CEAC visa status check", "https://ceac.state.gov/CEACStatTracker/Status.aspx")],
    },
    {
        "slug": "eb2-eb3-india-china-backlog",
        "title": "EB-2 and EB-3 backlogs for India and China explained",
        "short": "EB-2 and EB-3 backlogs",
        "desc": "Why employment-based green cards for people born in India and China take so long, how the 7% per-country cap and annual limits work, the current EB-2 and EB-3 cut-off dates, and the rules that protect you while you wait.",
        "tool": ("/us/visa-bulletin/eb2/", "See this month’s EB-2 dates"),
        "body": """
<p>EB-2 (advanced degree or exceptional ability) and EB-3 (skilled workers, professionals and other workers) are the two largest employment-based green card categories. For most of the world the wait is a few years. For people born in India it is more than a decade, and for people born in China it is several years longer than for everyone else. The reason is not processing speed but arithmetic: a fixed number of visas, a per-country cap, and very high demand.</p>
<h2>The numbers behind the line</h2>
<ul><li>Employment-based immigration is capped at about <b>140,000 visas a year</b>, plus any unused family numbers from the year before.</li>
<li><b>EB-2 and EB-3 each get 28.6%</b> of that total, roughly 40,000 visas each. Within EB-3, at most 10,000 go to “other workers” (jobs needing less than two years of training).</li>
<li>Spouses and children use visas from the same total, so one principal applicant often uses two to four visas.</li>
<li>No country may receive more than <b>7% of all family and employment preference visas</b> in a year. Because India and China account for a large share of employment demand, they hit that cap and get their own, older dates.</li></ul>
<h2>Where the line stands now</h2>
<!--VB:EB2,EB3-->
<p>Compare your priority date (usually the date the PERM labor certification was filed) with the final action date in the row for your country of birth. Your citizenship does not matter; your birthplace does, with a few exceptions such as cross-chargeability to a spouse’s country of birth.</p>
<h2>Why the dates can move backwards</h2>
<p>The State Department sets the dates so that the year’s visas are used but not exceeded. When more applicants than expected become current, the date retrogresses, sometimes by years. This happens most often near the end of the fiscal year (July to September). Numbers left unused by EB-1 can fall down to EB-2, and unused EB-2 numbers to EB-3, which is why the dates sometimes jump forward in the autumn.</p>
<h2>Rules that protect you while you wait</h2>
<ul><li><b>Keeping your priority date.</b> Once an I-140 is approved, the priority date generally stays with you even if you change employers, unless the approval is revoked for fraud or error. A new employer files a new PERM and I-140 but you keep the earlier date.</li>
<li><b>Moving between EB-2 and EB-3.</b> When EB-3 dates are ahead of EB-2 for your country, an employer can file a second I-140 in EB-3 (often called a “downgrade”), and when your job qualifies for EB-2 later, an “upgrade” works the other way. You keep the earliest priority date.</li>
<li><b>H-1B beyond six years.</b> Under AC21, an H-1B worker with an approved I-140 who cannot file for adjustment because of the per-country cap can extend H-1B status in three-year steps until the green card is decided.</li>
<li><b>Job portability after I-485.</b> If your I-485 has been pending for 180 days or more, you can usually move to a same or similar job and keep the case, using Form I-485 Supplement J.</li>
<li><b>Children.</b> The Child Status Protection Act can reduce a child’s age by the time the I-140 was pending, but in a long backlog children can still age out. Check this early with an attorney.</li></ul>
<h2>Filing early with the dates for filing chart</h2>
<p>If you are in the United States, USCIS sometimes lets you file Form I-485 when your priority date is earlier than the date for filing, even though it cannot be approved until the final action date is reached. Filing gives you a work permit and travel document and starts the 180-day clock for job portability. USCIS announces each month which chart it accepts.</p>
<h2>How to plan around the backlog</h2>
<p>Track the final action date for your country and category each month on our <a href="/us/visa-bulletin/eb2/">EB-2</a> and <a href="/us/visa-bulletin/eb3/">EB-3</a> pages, and look at the history to see how many months the date moves in a typical year. If you qualify for EB-1 (extraordinary ability, outstanding researchers, multinational managers), that category usually moves much faster for India and China and is worth discussing with an attorney.</p>
""",
        "sources": [("U.S. Department of State: Visa Bulletin", "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html"),
                    ("INA section 203(b): employment-based preference allocation (8 U.S.C. 1153)", "https://www.law.cornell.edu/uscode/text/8/1153"),
                    ("INA section 202(a)(2): per-country limit (8 U.S.C. 1152)", "https://www.law.cornell.edu/uscode/text/8/1152"),
                    ("USCIS: Adjustment of Status Filing Charts", "https://www.uscis.gov/green-card/green-card-processes-and-procedures/visa-availability-priority-dates/adjustment-of-status-filing-charts-from-the-visa-bulletin"),
                    ("USCIS Policy Manual: job portability (Supplement J)", "https://www.uscis.gov/policy-manual/volume-7-part-e-chapter-5")],
    },
    {
        "slug": "h1b-weighted-selection-lottery",
        "title": "H-1B weighted selection: how the wage-based lottery works",
        "short": "H-1B weighted selection",
        "desc": "How the H-1B cap registration works since the 2025 final rule: entries by wage level, the 85,000 cap and master’s round, registration dates and fees, the $100,000 fee for some petitions, and what to prepare for the next season.",
        "tool": ("/us/uscis/monthly/", "See USCIS processing data"),
        "body": """
<p>Every year more people are registered for an H-1B than the law allows. Until 2026 USCIS picked registrations at random. A Department of Homeland Security final rule published on 29 December 2025 replaced the pure lottery with a <b>weighted selection</b>: everyone still has a chance, but jobs at higher wage levels are entered more times.</p>
<h2>The cap</h2>
<p>The H-1B cap is <b>65,000 visas a year</b>, plus <b>20,000</b> more for people with a U.S. master’s degree or higher. USCIS first selects for the regular cap from everyone, then runs a second round for the advanced degree exemption among master’s holders not already picked. Employers that are exempt from the cap, such as universities, their affiliated nonprofits and nonprofit or government research organisations, do not take part.</p>
<h2>How the weighting works</h2>
<p>The employer states in the registration which Department of Labor wage level the offered salary reaches for the occupation and work location. The level decides how many times the person is entered into the selection pool:</p>
<div class="tablewrap"><table><thead><tr><th>Wage level of the offered salary</th><th class="num">Entries in the pool</th><th>Typical role</th></tr></thead><tbody>
<tr><td>Level IV</td><td class="num">4</td><td>Fully competent, senior or specialist role</td></tr>
<tr><td>Level III</td><td class="num">3</td><td>Experienced role</td></tr>
<tr><td>Level II</td><td class="num">2</td><td>Qualified, some experience</td></tr>
<tr><td>Level I</td><td class="num">1</td><td>Entry level</td></tr></tbody></table></div>
<p>So a Level IV registration is four times as likely to be picked as a Level I registration. Selection is still by <b>unique beneficiary</b>: several employers registering the same person do not multiply that person’s chances, and when the person is picked all of their registrations are selected together. Where the registrations show different wage levels, the rule weights the person at the lowest of them.</p>
<h2>The season in practice</h2>
<p>For the FY 2027 cap the registration period ran from 4 to 19 March 2026, with a <b>$215 registration fee</b> per beneficiary, and USCIS notified selected registrants by 31 March. Petitions could be filed from 1 April for jobs starting on 1 October. USCIS usually announces the next season’s dates in January or February; until it does, plan around a registration window in early to mid-March 2027 for FY 2028.</p>
<p>The wage level in the registration must match the petition that follows. If the later Labor Condition Application or petition shows a lower wage level than the registration, USCIS can deny or revoke the petition.</p>
<h2>The $100,000 payment</h2>
<p>A presidential proclamation of 19 September 2025 requires an additional <b>$100,000 payment</b> for certain new H-1B petitions. USCIS guidance applies it mainly to petitions for workers who are outside the United States and will get the visa at a consulate. People already in the U.S. who change status, for example from F-1 student status, extensions and most amendments generally do not trigger it. Check the current USCIS guidance before filing, because exceptions and litigation can change who pays.</p>
<h2>What employers and candidates can prepare</h2>
<ol><li>Find the correct SOC occupation code and work location, then check the offered salary against the Department of Labor’s OFLC wage levels for that area.</li>
<li>Decide whether the role genuinely sits at a higher level; an inflated level that the petition cannot support is a risk.</li>
<li>For F-1 students, confirm that a change of status will be possible and that cap-gap protection applies.</li>
<li>Keep the role, location and salary consistent from registration to petition.</li></ol>
<h2>What it means for your chances</h2>
<p>Exact odds depend on how many registrations come in at each level, which USCIS publishes only after the season. In general, Level I registrations now have lower odds than under the old lottery and Level III and IV registrations higher odds, while master’s holders still get the extra chance in the second round.</p>
""",
        "sources": [("Federal Register, 29 Dec 2025: Weighted Selection Process for Registrants and Petitioners Seeking To File Cap-Subject H-1B Petitions (final rule)", "https://www.federalregister.gov/d/2025-23853"),
                    ("USCIS: H-1B electronic registration process", "https://www.uscis.gov/working-in-the-united-states/temporary-workers/h-1b-specialty-occupations/h-1b-electronic-registration-process"),
                    ("USCIS: FY 2027 H-1B cap initial registration period announcement (30 Jan 2026)", "https://content.govdelivery.com/accounts/USDHSCIS/bulletins/406da02"),
                    ("Department of Labor: OFLC wage search", "https://flag.dol.gov/wage-data/wage-search"),
                    ("USCIS: H-1B specialty occupations", "https://www.uscis.gov/working-in-the-united-states/h-1b-specialty-occupations")],
    },
    {
        "slug": "uk-skilled-worker-salary-threshold",
        "title": "UK Skilled Worker visa salary threshold: £41,700 and the going rate",
        "short": "Skilled Worker salary rules",
        "desc": "How the Skilled Worker salary test works since 22 July 2025: the £41,700 general threshold, occupation going rates, the £33,400 reduced options, the RQF 6 skill level, the B2 English rule from January 2026 and what applies to extensions.",
        "tool": ("/uk/skilled-worker-salary-calculator/", "Check a salary against the rules"),
        "body": """
<p>To sponsor a Skilled Worker, a UK employer must offer a salary that passes <b>two tests at once</b>: a general annual threshold, and the “going rate” for the job’s occupation code. Both rose on 22 July 2025, when the government also raised the skill level for new sponsorship to degree level.</p>
<h2>The general rule</h2>
<p>For most new applicants the salary must be at least <b>£41,700 a year</b> or the <b>going rate</b> for the occupation, whichever is higher. A £42,000 offer fails if the going rate for that occupation code is £45,000. Only guaranteed basic pay counts: allowances, bonuses and overtime are not included. For part-time work, the going rate is pro-rated to the hours but the £41,700 floor is not.</p>
<h2>Going rates</h2>
<p>Each eligible occupation has its own going rate, listed by SOC 2020 code in the Immigration Rules (Appendix Skilled Occupations). Rates are set from UK earnings data and assume a 37.5-hour week. Our <a href="/uk/going-rates/">going rates table</a> lists every code with its annual and hourly rate, and the <a href="/uk/skilled-worker-salary-calculator/">salary calculator</a> runs both tests for a given job and salary.</p>
<h2>Lower salary options</h2>
<p>Some applicants can be paid less, down to <b>£33,400 a year</b>, and a reduced percentage of the going rate, if one of the following applies:</p>
<ul><li><b>New entrant:</b> under 26, a recent UK graduate or Graduate visa holder switching, or working towards a recognised professional qualification.</li>
<li><b>PhD relevant to the job:</b> a lower percentage of the going rate applies, with a bigger reduction for a STEM PhD.</li>
<li><b>Immigration Salary List:</b> some shortage occupations allowed a discount; the government has said the list will be phased out, with entries marked for removal at the end of 2026.</li></ul>
<p>Health and education jobs on national pay scales follow those scales instead of the standard going rates.</p>
<h2>Skill level: degree-level jobs only</h2>
<p>Since 22 July 2025, new Skilled Worker sponsorship is limited to “higher skilled” occupations at RQF level 6 (degree level). Jobs at RQF levels 3 to 5 can only be sponsored if they are on the Immigration Salary List or the Temporary Shortage List. People who were already sponsored in a medium-skilled job before 22 July 2025 can usually extend, change employer or switch within that job under transitional rules.</p>
<h2>English: B2 from 8 January 2026</h2>
<p>First-time Skilled Worker applications made on or after 8 January 2026 must show English at CEFR level <b>B2</b> (upper-intermediate) in reading, writing, speaking and listening, up from B1. People whose earlier Skilled Worker permission required B1 can rely on B1 when they extend. Nationals of majority English-speaking countries and holders of degrees taught in English can meet the requirement in other ways.</p>
<h2>Extensions and older visas</h2>
<p>Workers whose first certificate of sponsorship was issued before 4 April 2024 have lower thresholds when they extend or change employer (£31,300 general threshold since 22 July 2025). Their settlement application also uses those lower figures. Check which table applies before relying on a lower rate.</p>
<h2>Checklist for employers</h2>
<ol><li>Pick the SOC 2020 code that matches the duties, not the job title.</li>
<li>Check the code is eligible at RQF 6, or on the Temporary Shortage List.</li>
<li>Compare the guaranteed basic salary with both £41,700 and the going rate for the hours worked.</li>
<li>Confirm the worker’s English evidence meets B2 for a first application.</li>
<li>Assign the certificate of sponsorship; the worker must apply within three months.</li></ol>
""",
        "sources": [("GOV.UK: Skilled Worker visa, your job (salary requirements)", "https://www.gov.uk/skilled-worker-visa/your-job"),
                    ("GOV.UK: Skilled Worker visa going rates (Appendix Skilled Occupations)", "https://www.gov.uk/government/publications/skilled-worker-visa-going-rates-for-eligible-occupations"),
                    ("GOV.UK: English language requirement levels for immigration applications (8 Jan 2026)", "https://www.gov.uk/government/publications/english-language-requirement-levels-for-immigration-applications/english-language-requirement-levels-for-immigration-applications"),
                    ("GOV.UK: Statement of changes to the Immigration Rules HC 997 (1 July 2025)", "https://www.gov.uk/government/publications/statement-of-changes-to-the-immigration-rules-hc-997-1-july-2025"),
                    ("Migration Advisory Committee: review of salary requirements (Jan 2026)", "https://www.gov.uk/government/publications/review-of-salary-requirements")],
    },
    {
        "slug": "express-entry-category-based-draws",
        "title": "Express Entry category-based draws in 2026: categories, cut-offs and who gets invited",
        "short": "Express Entry categories 2026",
        "desc": "The 2026 Express Entry categories announced by IRCC, how category-based rounds work, the CRS cut-offs and invitation numbers for each draw type this year, and how to tell whether a category can help you.",
        "tool": ("/canada/express-entry/draws/", "See every Express Entry draw"),
        "body": """
<p>Express Entry ranks candidates by their Comprehensive Ranking System (CRS) score. In a <b>category-based</b> round, IRCC invites only candidates who meet a category’s conditions, such as French ability or work experience in a listed occupation, so the cut-off score can be far lower than in a general round. In 2026 these rounds, together with Canadian Experience Class and provincial nominee rounds, made up nearly all invitations.</p>
<h2>The 2026 categories</h2>
<p>On 18 February 2026 the immigration minister announced the categories for the year. They continue the existing categories that IRCC says are working and add new ones focused on people with Canadian experience:</p>
<ul><li><b>Continued:</b> strong French-language skills; health care and social services; trades.</li>
<li><b>New for 2026:</b> physicians with Canadian work experience (announced in December 2025, first round in February 2026); researchers and senior managers with Canadian work experience; transport occupations such as pilots, aircraft mechanics and inspectors; and highly skilled military recruits to the Canadian Armed Forces.</li></ul>
<p>Occupational categories are defined by NOC 2021 codes. You need the required amount of continuous work experience in an eligible occupation in the last three years, and you must still be eligible for one of the Express Entry programs (Canadian Experience Class, Federal Skilled Worker or Federal Skilled Trades).</p>
<h2>What 2026 looked like</h2>
<p>In the rounds held so far this year, French-language rounds invited the most people, at cut-offs far below every other draw type. Canadian Experience Class rounds were frequent and large, with cut-offs in the 500s. Provincial nominee rounds show the highest cut-offs only because a nomination adds 600 points; the score without it is much lower. The new categories for physicians and senior managers have so far run small rounds with low cut-offs. Our <a href="/guides/express-entry-2026-draws-analysis/">Express Entry 2026 analysis</a> breaks every round down by category, month and score, and updates after each draw.</p>
<h2>How a category round works</h2>
<ol><li>IRCC chooses the category, the number of invitations and the date, usually announced the same day.</li>
<li>All candidates who meet the category’s conditions are ranked by CRS score, and the top ones are invited down to the cut-off.</li>
<li>If several candidates share the cut-off score, the tie-breaking rule invites those who submitted their profile earliest.</li>
<li>An invited candidate has 60 days to submit the full permanent residence application, with proof of the work experience that put them in the category.</li></ol>
<h2>Does a category help you?</h2>
<ul><li><b>French:</b> NCLC 7 or higher in all four French abilities qualifies. This is the single strongest lever for most candidates, and French also adds CRS points.</li>
<li><b>Occupation categories:</b> check that your main duties match the NOC code, not just your title. Experience claimed for a category must be documented with reference letters listing duties and hours.</li>
<li><b>Canadian experience:</b> the new 2026 categories for physicians, researchers and senior managers require experience gained in Canada, so they mostly help people already working here.</li></ul>
<p>Use our <a href="/canada/express-entry/crs-calculator/">CRS calculator</a> to see your score, and compare it with the cut-offs above and on the <a href="/canada/express-entry/draws/">draws page</a>, which lists every round since 2015.</p>
""",
        "sources": [("IRCC news release, 18 Feb 2026: Canada prioritizes top talent in 2026 Express Entry categories", "https://www.canada.ca/en/immigration-refugees-citizenship/news/2026/02/canada-prioritizes-top-talent-in-2026-immigration-express-entry-categories.html"),
                    ("IRCC: Express Entry rounds of invitations, category-based selection", "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/submit-profile/rounds-invitations/category-based-selection.html"),
                    ("IRCC: Express Entry rounds of invitations", "https://www.canada.ca/en/immigration-refugees-citizenship/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html"),
                    ("IRCC: Comprehensive Ranking System criteria", "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/check-score/crs-criteria.html")],
    },
    {
        "slug": "f2a-visa-spouses-children-green-card-holders",
        "title": "F2A visa: spouses and children of green card holders",
        "short": "The F2A visa",
        "desc": "Who qualifies for the F2A category, how long the wait is in the latest Visa Bulletin, why Mexico is different, and what changes when the sponsor becomes a U.S. citizen.",
        "tool": ("/us/visa-bulletin/f2a/", "See this month’s F2A dates"),
        "body": """
<p>F2A is the family preference category for the <b>husband, wife or unmarried child under 21 of a green card holder</b>. It is the fastest of the family preference lines, because the law gives it a large share of the visas and lets most of them ignore the limit per country.</p>
<h2>How long is the wait now?</h2>
<p>The table shows how long before the bulletin month the people now reaching the front of the line had filed.</p>
<!--VBWAIT:F2A-->
<p>This is only the time spent waiting for a visa number. USCIS also has to approve the petition, and the green card application or consular interview comes after that. So a short wait in the table does not mean a green card within weeks.</p>
<h2>Who qualifies</h2>
<ul><li><b>The petitioner</b> is a lawful permanent resident.</li>
<li><b>The beneficiary</b> is the resident’s spouse, or their unmarried child under 21.</li>
<li><b>Derivatives:</b> the unmarried children under 21 of a spouse can be included in the same petition.</li></ul>
<p>Unmarried sons and daughters aged 21 or over belong to <b>F2B</b>, a separate and much slower line. Green card holders cannot petition for married children, parents, brothers or sisters.</p>
<h2>How many visas there are</h2>
<p>The second preference as a whole, F2A and F2B together, gets at least 114,200 visas a year. F2A receives 77% of that number, which is about 87,900. Three quarters of the F2A visas are exempt from the 7% limit per country, so applicants from high-demand countries wait far less here than in the F-1, F-3 or F-4 categories.</p>
<h2>Why Mexico has its own date</h2>
<p>The bulletin splits F2A into two pools. The exempt visas go to applicants from every country, in order of priority date. The rest count toward the per-country limit and are open to every country except Mexico. Mexican applicants can use only the exempt pool, so their date is earlier than everyone else’s.</p>
<h2>This month’s dates</h2>
<!--VB:F2A-->
<p>The two charts do different jobs. A visa can be issued only when your priority date is earlier than the <b>final action date</b>. The <b>dates for filing</b> chart lets you hand in documents or, in months when USCIS accepts that chart, file Form I-485 earlier. See <a href="/guides/how-to-read-the-visa-bulletin/">how to read the Visa Bulletin</a>.</p>
<h2>If the petitioner becomes a U.S. citizen</h2>
<p>The petition converts by itself; there is no need to start again.</p>
<ul><li><b>A spouse, and an unmarried child under 21,</b> become immediate relatives. That category has no annual limit, so there is no priority date to wait for.</li>
<li><b>A child who has turned 21</b> moves to F-1, or stays with F2B if that line is faster and they opt out in writing. The original priority date is kept.</li>
<li><b>Children included only as derivatives of the spouse lose that place.</b> An immediate relative’s child cannot ride on the parent’s petition and needs one of their own. If the family has children on one petition, ask a lawyer before the naturalization date.</li></ul>
<h2>Children close to 21</h2>
<p>The Child Status Protection Act subtracts the time the petition was pending from the child’s age on the day a visa becomes available. USCIS gives this example: a child who is 21 years and 4 months old when the visa becomes available, and whose petition was pending for 6 months, has a protected age of 20 years and 10 months and still counts as a child. Two conditions apply: the child must remain unmarried, and must seek permanent residence within one year of the visa becoming available, for example by filing Form I-485.</p>
<h2>The steps</h2>
<ol><li><b>File Form I-130</b> for the spouse or child. The day USCIS receives it is the priority date.</li>
<li><b>Watch the bulletin.</b> Compare the priority date with the F2A column for the beneficiary’s country of birth.</li>
<li><b>In the United States:</b> a beneficiary who is eligible to adjust can file Form I-485 when the chart USCIS uses that month allows it.</li>
<li><b>Abroad:</b> the National Visa Center collects the fees, the DS-260 form and the civil documents, and the consulate holds the interview.</li></ol>
""",
        "sources": [("U.S. Department of State: Visa Bulletin for December 2026 (statutory numbers and F2A note)", "https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin/2027/visa-bulletin-for-december-2026.html"),
                    ("8 U.S.C. 1153: allocation of immigrant visas", "https://www.law.cornell.edu/uscode/text/8/1153"),
                    ("8 CFR 204.2: petitions for relatives and automatic conversion", "https://www.law.cornell.edu/cfr/text/8/204.2"),
                    ("USCIS: Child Status Protection Act", "https://www.uscis.gov/green-card/green-card-processes-and-procedures/child-status-protection-act-cspa"),
                    ("USCIS: Form I-130, Petition for Alien Relative", "https://www.uscis.gov/i-130")],
    },
    {
        "slug": "uk-scale-up-visa-sponsors",
        "title": "UK Scale-up visa: which companies can sponsor and how it works",
        "short": "UK Scale-up visa",
        "desc": "The Scale-up Worker visa explained: how many companies hold the licence, what makes a business a scale-up, the £39,100 salary rule and leaving after six months.",
        "tool": ("/uk/sponsor-register/route/scale-up/", "See every Scale-up sponsor"),
        "body": """
<p>The Scale-up Worker visa lets a fast-growing UK company hire a skilled worker from abroad. Its attraction is freedom: after six months the worker can leave the sponsor and take another job without a new certificate. Its problem is that very few companies have the licence.</p>
<h2>How many companies can sponsor</h2>
<!--ROUTE:Scale-up-->
<p>The full list, with towns and ratings, is on our <a href="/uk/sponsor-register/route/scale-up/">Scale-up sponsors page</a>. Being on it means the company may sponsor on this route. It does not mean it has a vacancy.</p>
<h2>What makes a company a scale-up</h2>
<p>There are two ways for a business to get the licence.</p>
<ul><li><b>Standard pathway.</b> The business has grown by at least 20% a year on average over three years, in turnover or in staff, and had at least 10 employees at the start of the three years. The Home Office checks this against tax records held by HMRC.</li>
<li><b>Endorsing body pathway.</b> For businesses too young to show three years of records. They need at least 10 employees, less than four years of HMRC history, an endorsement from an approved body and at least three of five growth signs, such as £1 million or more raised in a single funding round.</li></ul>
<p>The licence lasts four years and cannot be renewed. After that a company that wants to keep sponsoring needs a licence for another route, usually Skilled Worker. Sponsors do not pay the Immigration Skills Charge for Scale-up workers.</p>
<h2>What the worker needs</h2>
<ul><li>A confirmed job offer from a licensed scale-up business for at least 6 months, with a certificate of sponsorship used within 3 months.</li>
<li>A job on the list of eligible occupations.</li>
<li>Pay of at least <b>£39,100 a year</b> or the going rate for the occupation, whichever is higher. You can look up going rates by code on our <a href="/uk/going-rates/">going rates pages</a>.</li>
<li>English and enough savings, under the rules on GOV.UK.</li></ul>
<p>The application fee is £937 for each person, plus the healthcare surcharge for each year of the stay.</p>
<h2>After six months</h2>
<p>The first visa lasts two years. For the first six months you work for the sponsor. After that you can stay, move to another employer, or work for yourself, with no new sponsor.</p>
<p>The catch comes at the extension. You extend for three years at a time without a sponsor, but you must show that you earned the required salary in PAYE employment during at least half of your last stay. For a two-year visa that is at least 12 months. For a certificate issued on or after 22 July 2025 the figure is £39,100 a year. Self-employed income does not count, and if you hold two jobs at once only the higher salary counts. After five years you may be able to apply to settle.</p>
<h2>Scale-up or Skilled Worker?</h2>
<div class="tablewrap"><table><thead><tr><th></th><th>Scale-up</th><th>Skilled Worker</th></tr></thead><tbody>
<!--ROUTEROW-->
<tr><td>Changing employer</td><td>Free after 6 months</td><td>Needs a new sponsor and a new application</td></tr>
<tr><td>Extension</td><td>Based on PAYE earnings, no sponsor needed</td><td>Needs a sponsor</td></tr>
</tbody></table></div>
<p>For most people the choice is made by the employer: if it holds only a Skilled Worker licence, that is the route. If you have an offer from a company on the Scale-up list, ask which licence it plans to use. For the salary rules on the main route, see the <a href="/guides/uk-skilled-worker-salary-threshold/">Skilled Worker salary threshold</a>.</p>
""",
        "sources": [("GOV.UK: Scale-up Worker visa", "https://www.gov.uk/scale-up-worker-visa"),
                    ("GOV.UK: Scale-up Worker visa, your job", "https://www.gov.uk/scale-up-worker-visa/your-job"),
                    ("GOV.UK: Scale-up Worker visa, extend your visa", "https://www.gov.uk/scale-up-worker-visa/extend-your-visa"),
                    ("Home Office: Sponsor a Scale-up Worker, guidance for sponsors", "https://www.gov.uk/government/publications/sponsor-a-scale-up-worker/guidance-for-sponsors-sponsor-a-scale-up-worker-workers-and-temporary-workers-accessible"),
                    ("Home Office: Register of licensed sponsors, workers", "https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers")],
    },
]


def build(pages, page, intro):
    idx = "/guides/"
    crumbs = [("/", "VisaTide"), (idx, "Guides")]
    lis = "".join(f'<li><a href="{idx}{g["slug"]}/"><b>{e(g["title"])}</b></a><br>{e(g["desc"])}</li>' for g in GUIDES)
    body = intro("Immigration guides", "Plain-English explainers for the official data on VisaTide.", crumbs)
    body += f'<section><div class="wrap prose"><ul>{lis}</ul></div></section>'
    pages[idx] = page(idx, "Immigration guides: Visa Bulletin and UK sponsor register explained | VisaTide",
                      "Plain-English guides to the U.S. Visa Bulletin, green card backlogs, the H-1B lottery, UK visa sponsorship and salary rules, and Express Entry draws.", body, "guides")
    for g in GUIDES:
        u = f"{idx}{g['slug']}/"
        src = "".join(f'<li><a href="{s}" rel="noopener">{e(t)}</a></li>' for t, s in g["sources"])
        more = "".join(f'<li><a href="{idx}{x["slug"]}/">{e(x["title"])}</a></li>' for x in GUIDES if x is not g)
        body = intro(g["title"], e(g["desc"]), crumbs + [(u, g["short"])])
        body += f"""<section><div class="wrap prose">{fill(g["body"])}
<p><a class="btn" href="{g["tool"][0]}">{e(g["tool"][1])}</a></p>
<h2>Sources</h2><ul>{src}</ul>
<p class="note">Written and reviewed by <a href="https://sahirgur.com/" rel="author">Sahir Gür</a>, editor (<a href="/editorial-policy/">editorial policy</a>). Last reviewed {REVIEWED}. General information, not legal advice. For your own case, speak to a licensed immigration lawyer or regulated adviser.</p>
{f"<h2>More guides</h2><ul>{more}</ul>" if more else ""}</div></section>"""
        pages[u] = page(u, f"{g['title']} | VisaTide", g["desc"], body, "guides")
    return GUIDES
