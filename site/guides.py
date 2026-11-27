"""Explainer guides: /guides/ and /guides/<slug>/."""
from html import escape as e

REVIEWED = "2026-11-27"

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
<p class="note">Last reviewed {REVIEWED}. General information, not legal advice. For your own case, speak to a licensed immigration lawyer or regulated adviser.</p>
{f"<h2>More guides</h2><ul>{more}</ul>" if more else ""}</div></section>"""
        pages[u] = page(u, f"{g['title']} | VisaTide", g["desc"], body, "guides")
    return GUIDES
