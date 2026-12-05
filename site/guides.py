"""Explainer guides: /guides/ and /guides/<slug>/."""
from html import escape as e

REVIEWED = "2026-12-02"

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
]


def build(pages, page, intro):
    idx = "/guides/"
    crumbs = [("/", "VisaTide"), (idx, "Guides")]
    lis = "".join(f'<li><a href="{idx}{g["slug"]}/"><b>{e(g["title"])}</b></a><br>{e(g["desc"])}</li>' for g in GUIDES)
    body = intro("Immigration guides", "Plain-English explainers for the official data on VisaTide.", crumbs)
    body += f'<section><div class="wrap prose"><ul>{lis}</ul></div></section>'
    pages[idx] = page(idx, "Immigration guides: Visa Bulletin and UK sponsor register explained | VisaTide",
                      "Plain-English guides to reading the U.S. Visa Bulletin and the UK register of licensed sponsors.", body, "guides")
    for g in GUIDES:
        u = f"{idx}{g['slug']}/"
        src = "".join(f'<li><a href="{s}" rel="noopener">{e(t)}</a></li>' for t, s in g["sources"])
        more = "".join(f'<li><a href="{idx}{x["slug"]}/">{e(x["title"])}</a></li>' for x in GUIDES if x is not g)
        body = intro(g["title"], e(g["desc"]), crumbs + [(u, g["short"])])
        body += f"""<section><div class="wrap prose">{g["body"]}
<p><a class="btn" href="{g["tool"][0]}">{e(g["tool"][1])}</a></p>
<h2>Sources</h2><ul>{src}</ul>
<p class="note">Written and reviewed by <a href="https://sahirgur.com/" rel="author">Sahir Gür</a>, editor (<a href="/editorial-policy/">editorial policy</a>). Last reviewed {REVIEWED}. General information, not legal advice. For your own case, speak to a licensed immigration lawyer or regulated adviser.</p>
{f"<h2>More guides</h2><ul>{more}</ul>" if more else ""}</div></section>"""
        pages[u] = page(u, f"{g['title']} | VisaTide", g["desc"], body, "guides")
    return GUIDES
