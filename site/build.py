#!/usr/bin/env python3
"""VisaTide static site. Reads data/ and writes dist/. Standard library only.

Usage: python3 site/build.py   (from the repo root)
"""
import csv, html, json, re, shutil, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import uk_sponsors, crs, clb, visa_bulletin, guides, salary, ee_comment, ee_year, seo, opendata
from datetime import date, datetime, timedelta
from pathlib import Path
import seo_len

ROOT = Path(__file__).resolve().parent.parent
DATA, SRC, DIST = ROOT / "data", ROOT / "site", ROOT / "dist"
SITE = "https://visatide.com"
INDEX = True  # open to search engines (approved 2026-11-23)
GTM_ID = "GTM-5GXRL23K"
# Consent Mode v2: storage denied by default for the UK, EEA and Switzerland until a consent banner (CMP) is added.
CONSENT_REGIONS = ["GB", "IS", "LI", "NO", "CH", "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT",
                   "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"]
GTM_HEAD = f"""<script>
window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',region:{json.dumps(CONSENT_REGIONS)}}});
gtag('consent','default',{{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'}});
(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');
</script>"""
GTM_BODY = f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
e = html.escape
CSS = " ".join(l.strip() for l in (Path(__file__).resolve().parent / "assets" / "site.css").read_text().splitlines())
LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="#7FD8CF"/>'
        '<stop offset="1" stop-color="#13A89E"/></linearGradient></defs><path d="M7 47c7-14 14-15 20-5s14 11 22-24" fill="none" stroke="url(#lg)" '
        'stroke-width="6.5" stroke-linecap="round"/><circle cx="51.5" cy="13.5" r="5.5" fill="#F26B4F"/></svg>')
TIDE = ('<svg class="tide" viewBox="0 0 1440 84" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M0 50C160 30 300 70 480 52S820 18 1000 40 1300 66 1440 44V84H0Z" fill="#F4F7F7"/>'
        '<path d="M0 40C180 18 320 62 500 44S840 8 1020 30 1310 58 1440 34" fill="none" stroke="#13A89E" stroke-width="2" opacity=".9"/>'
        '<path d="M0 28C200 8 340 50 520 34S860 0 1040 20 1320 46 1440 24" fill="none" stroke="#13A89E" stroke-width="1.2" opacity=".45"/>'
        '<path d="M0 16C220 0 360 38 540 24S880-6 1060 10 1330 34 1440 14" fill="none" stroke="#7FD8CF" stroke-width="1" opacity=".3"/>'
        '</svg><i class="sun" aria-hidden="true"></i>')

CAT = {  # slug -> (label, chart group)
    "general": ("All programs", "general"), "cec": ("Canadian Experience Class", "cec"), "pnp": ("Provincial Nominee Program", "pnp"),
    "fsw": ("Federal Skilled Worker", "general"), "fst": ("Federal Skilled Trades", "category"), "french": ("French proficiency", "french"),
    "healthcare": ("Healthcare", "category"), "stem": ("STEM", "category"), "trades": ("Trades", "category"),
    "transport": ("Transport", "category"), "agriculture": ("Agriculture", "category"), "education": ("Education", "category"),
    "senior-managers": ("Senior managers", "category"), "physicians": ("Physicians", "category"), "military": ("Military recruits", "category"),
    "other": ("Other", "category"),
}
GROUPS = [("pnp", "Provincial Nominee", "#F26B4F"), ("cec", "Canadian Experience", "#13315C"),
          ("general", "All programs", "#13A89E"), ("category", "Occupation categories", "#7A9CB8"), ("french", "French", "#7B5EB0")]


def fmt(n):
    return f"{n:,}" if isinstance(n, int) else "–"


def human(d):
    return datetime.strptime(d, "%Y-%m-%d").strftime("%-d %B %Y")


PAGED = re.compile(r"/(page/)?\d+/$")  # page 2+ of long lists: crawled for links, kept out of the index
DATASETS = {}  # path -> schema.org Dataset fields (filled in build())
THIN = set()  # list pages kept for visitors but out of the index (filled by modules before page() is called)


def noindex(path):
    if PAGED.search(path) and not path.startswith("/uk/going-rates/"):  # 4-digit occupation codes are pages, not page numbers
        return True
    m = re.match(r"(/uk/sponsor-register/town/[^/]+/)", path)
    return bool(m and m.group(1) in THIN)


def page(path, title, desc, body, current=""):
    title, desc = seo_len.short_title(title), seo_len.short_desc(desc)
    nav = [("/us/visa-bulletin/", "Visa Bulletin", "vb"), ("/us/uscis/monthly/", "USCIS backlog", "us"), ("/canada/express-entry/draws/", "Express Entry", "ee"), ("/canada/express-entry/crs-calculator/", "CRS calculator", "crs"), ("/uk/sponsor-register/", "UK sponsor register", "uk"), ("/uk/skilled-worker-salary-calculator/", "UK salary check", "sal"),
           ("/guides/", "Guides", "guides"), ("/about/", "About the data", "about")]
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == current else ""}>{t}</a>' for h, t, k in nav)
    robots = ("" if not noindex(path) else '<meta name="robots" content="noindex, follow">\n') if INDEX else '<meta name="robots" content="noindex">\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="VisaTide">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B2545">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
{seo.script(seo.graph(path, body, SITE, "VisaTide", "Public immigration data for the US, UK and Canada, kept with its history: Express Entry draws, the UK sponsor register, UK going rates, the Visa Bulletin and USCIS backlogs.", guides.GUIDES, guides.REVIEWED, DATASETS))}<style>{CSS}</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1543873596510156" crossorigin="anonymous"></script>
</head>
<body>
{GTM_BODY}
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="/">{LOGO}VisaTide</a>
<nav class="nav" aria-label="Main">{links}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div><b>VisaTide</b>Public government immigration data, kept with its history. Not legal advice and not affiliated with any government.</div>
<div><b>Data</b><ul><li><a href="/canada/express-entry/draws/">Express Entry draws</a></li><li><a href="/canada/express-entry/crs-calculator/">CRS calculator</a></li><li><a href="/canada/express-entry/clb-converter/">IELTS to CLB converter</a></li><li><a href="/uk/sponsor-register/">UK sponsor register</a></li><li><a href="/uk/skilled-worker-salary-calculator/">Skilled Worker salary calculator</a></li><li><a href="/us/visa-bulletin/">Visa Bulletin</a></li><li><a href="/us/uscis/monthly/">USCIS backlog</a></li></ul></div>
<div><b>About</b><ul><li><a href="/about/">About the data</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/terms/">Terms of use</a></li><li><a href="/editorial-policy/">Editorial policy</a></li><li><a href="/open-data/">Open data</a></li><li><a href="/contact/">Contact</a></li></ul></div>
</div>
<div class="wrap" style="margin-top:18px;font-size:13px;opacity:.8">VisaTide is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom.</div>
</footer>
</body>
</html>
"""


def intro(h1, p, crumbs=None):
    c = ""
    if crumbs:
        c = '<div class="crumbs">' + " / ".join(f'<a href="{u}">{e(t)}</a>' for u, t in crumbs) + "</div>"
    return f'<section class="intro"><div class="wrap">{c}<h1>{e(h1)}</h1><p>{p}</p></div>{TIDE}</section>'


# ---------- Express Entry ----------

def tag(slug):
    label, group = CAT.get(slug, (slug, "category"))
    return f'<span class="tag {group}">{e(label)}</span>'


def crs_chart(draws, months=24, autoscale=False):
    since = (date.today() - timedelta(days=months * 30.5)).isoformat()
    pts = [d for d in draws if d["date"] >= since and d["crs_cutoff"]]
    if not pts:
        return ""
    W, H, L, R, T, B = 1000, 380, 52, 16, 14, 34
    d0 = datetime.strptime(min(p["date"] for p in pts), "%Y-%m-%d")
    d1 = datetime.strptime(max(p["date"] for p in pts), "%Y-%m-%d")
    span = max((d1 - d0).days, 1)
    lo, hi = min(300, min(p["crs_cutoff"] for p in pts) // 100 * 100), 900
    if autoscale:
        lo = max(0, (min(p["crs_cutoff"] for p in pts) - 20) // 50 * 50)
        hi = min(1200, (max(p["crs_cutoff"] for p in pts) + 70) // 50 * 50)
    x = lambda d: L + (datetime.strptime(d, "%Y-%m-%d") - d0).days / span * (W - L - R)
    y = lambda v: T + (hi - min(max(v, lo), hi)) / (hi - lo) * (H - T - B)
    g = []
    for v in range(lo, hi + 1, 100 if hi - lo > 300 else 50):
        g.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#E3E9EE"/>'
                 f'<text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="12" fill="#627D98">{v}</text>')
    m = d0.replace(day=1)
    while m <= d1:
        if m >= d0 and m.month in (1, 4, 7, 10):
            xx = x(m.strftime("%Y-%m-%d"))
            g.append(f'<text x="{xx:.1f}" y="{H - 10}" text-anchor="middle" font-size="12" fill="#627D98">{m.strftime("%b %Y")}</text>')
        m = (m + timedelta(days=32)).replace(day=1)
    col = {k: c for k, _, c in GROUPS}
    dots = "".join(
        f'<circle cx="{x(p["date"]):.1f}" cy="{y(p["crs_cutoff"]):.1f}" r="{3 + min(p["invitations"] or 0, 6000) / 1500:.1f}" fill="{col[CAT.get(p["category"], ("", "category"))[1]]}" fill-opacity=".85">'
        f'<title>#{p["id"]} · {human(p["date"])} · {e(CAT.get(p["category"], (p["name"],))[0])} · CRS {p["crs_cutoff"]} · {fmt(p["invitations"])} invitations</title></circle>'
        for p in sorted(pts, key=lambda p: p["date"]))
    present = {CAT.get(p["category"], ("", "category"))[1] for p in pts}
    legend = "".join(f'<span><i style="background:{c}"></i>{e(t)}</span>' for k, t, c in GROUPS if k in present)
    return (f'<figure class="chart" style="margin:0"><svg viewBox="0 0 {W} {H}" role="img" aria-label="Lowest CRS score invited in each Express Entry draw over the last {months} months">'
            f'{"".join(g)}{dots}</svg><figcaption class="legend">{legend}<span>Dot size: number of invitations.{"" if autoscale else " Scores above 900 are drawn at the top."}</span></figcaption></figure>')


def pool_bars(p):
    rows = [("601-1200", "601–1200"), ("501-600", "501–600"), ("451-500", "451–500"), ("401-450", "401–450"),
            ("351-400", "351–400"), ("301-350", "301–350"), ("0-300", "0–300")]
    mx = max(p[k] for k, _ in rows) or 1
    return '<div class="bars">' + "".join(
        f'<div class="bar"><span>{t}</span><span><b style="width:{p[k] / mx * 100:.1f}%"></b></span><span class="num">{fmt(p[k])}</span></div>' for k, t in rows) + "</div>"


def ee_pages(pages):
    draws = json.loads((DATA / "ca-express-entry" / "draws.json").read_text(encoding="utf-8"))
    last = draws[0]
    year = last["date"][:4]
    this_year = [d for d in draws if d["date"].startswith(year)]
    inv_year = sum(d["invitations"] or 0 for d in this_year)
    prev_same = next((d for d in draws[1:] if d["category"] == last["category"]), None)
    delta = ""
    if prev_same and prev_same["crs_cutoff"] and last["crs_cutoff"]:
        dv = last["crs_cutoff"] - prev_same["crs_cutoff"]
        word = "higher" if dv > 0 else "lower" if dv < 0 else "the same as"
        cls = "down" if dv > 0 else "up"
        delta = (f'<span class="{cls}">{abs(dv) if dv else ""} {"points " if dv else ""}{word}</span> than the previous '
                 f'{e(CAT.get(last["category"], (last["name"],))[0])} draw on {human(prev_same["date"])}.')
    pool = last["pool"]

    cats = sorted({d["category"] for d in draws}, key=lambda c: -sum(1 for d in draws if d["category"] == c))
    btns = '<button type="button" data-f="" aria-pressed="true">All draws</button>' + "".join(
        f'<button type="button" data-f="{c}" aria-pressed="false">{e(CAT.get(c, (c,))[0])}</button>' for c in cats)
    rows = "".join(
        f'<tr data-c="{d["category"]}"><td class="num">{e(d["id"])}</td><td>{human(d["date"])}</td><td>{tag(d["category"])}'
        f'<div class="note">{e(d["name"])}</div></td><td class="num">{fmt(d["invitations"])}</td><td class="num"><b>{fmt(d["crs_cutoff"])}</b></td></tr>'
        for d in draws)

    body = intro("Express Entry draws: every round since 2015",
                 f'All {len(draws)} rounds of invitations published by IRCC, with the lowest CRS score invited in each. '
                 f'Updated automatically when a new draw is published. Latest draw: <b>#{e(last["id"])} on {human(last["date"])}</b>.',
                 [("/", "VisaTide"), ("/canada/express-entry/draws/", "Canada")])
    body += f"""<section><div class="wrap">
<div class="grid">
<div class="card"><div class="k">Latest draw · #{e(last["id"])}</div><div class="v">CRS {fmt(last["crs_cutoff"])}</div><div class="n">{tag(last["category"])} {fmt(last["invitations"])} invitations on {human(last["date"])}</div></div>
<div class="card"><div class="k">Compared with the last similar draw</div><div class="v" style="font-size:24px;margin-top:10px">{delta or "First draw of its kind."}</div></div>
<div class="card"><div class="k">Invitations in {year} so far</div><div class="v">{fmt(inv_year)}</div><div class="n">across {len(this_year)} draws</div></div>
</div>
<p style="margin:20px 0 0"><a class="btnlink" href="/canada/express-entry/crs-calculator/">Calculate your CRS score with the November 2026 rules</a></p>
<p style="margin:10px 0 0"><a href="/guides/express-entry-category-based-draws/">How category-based draws work, and the 2026 categories</a></p>
</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>Cut-off scores over the last two years</h2>
<p class="sub">Each dot is one draw. Provincial Nominee draws sit far above the rest because a provincial nomination adds 600 points.</p>
{crs_chart(draws)}
</div></section>
<section style="padding-top:0"><div class="wrap feature">
<div><h2>Who is in the pool</h2>
<p class="sub">CRS scores of candidates in the Express Entry pool as of {e(pool and last["pool_as_of"] or "–")}, as reported by IRCC with draw #{e(last["id"])}. Total: <b>{fmt(pool and pool["total"])}</b> profiles.</p>
{pool_bars(pool) if pool else '<p class="empty">No pool distribution was published with this draw.</p>'}</div>
<div class="card"><h3>How to read this</h3><p class="note" style="margin:0">A draw invites everyone in the chosen program or category whose score is at or above the cut-off. When several people share the cut-off score, IRCC invites those who created their profile before the tie-breaking time (for the latest draw: {e(last["tie_break"] or "not published")}).</p></div>
</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>All draws</h2>
<p class="sub">Filter by program or occupation category. Newest first.</p>
<div class="filters" role="group" aria-label="Filter draws">{btns}</div>
<div class="tablewrap"><table><thead><tr><th class="num">#</th><th>Date</th><th>Program or category</th><th class="num">Invitations</th><th class="num">CRS cut-off</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<button type="button" id="more" class="morebtn" hidden>Show more</button>
<p class="note">Source: Immigration, Refugees and Citizenship Canada, Express Entry rounds of invitations. Draw 91 was published as two rounds, 91a and 91b.</p>
</div></section>
<!--CATS-->
<script>
(function(){{var b=[].slice.call(document.querySelectorAll('.filters button')),r=[].slice.call(document.querySelectorAll('tbody tr')),m=document.getElementById('more'),f='',lim=50;
function go(){{var k=0,all=0;r.forEach(function(t){{var ok=!f||t.dataset.c===f;if(ok)all++;t.hidden=!(ok&&k<lim);if(ok&&k<lim)k++;}});m.hidden=all<=lim;m.textContent='Show more ('+(all-lim)+' older draws)';}}
b.forEach(function(x){{x.addEventListener('click',function(){{f=x.dataset.f;lim=50;b.forEach(function(y){{y.setAttribute('aria-pressed',y===x);}});go();}});}});
m.addEventListener('click',function(){{lim+=100;go();}});go();}})();
</script>"""
    body_main = body
    # ---- one page per program/category
    cat_links = []
    for c in cats:
        ds = [d for d in draws if d["category"] == c]
        if len(ds) < 3:
            continue
        label = "all-program" if c == "general" else CAT.get(c, (c,))[0]
        url = f"/canada/express-entry/draws/{c}/"
        cat_links.append(f'<a href="{url}">{e(label)}</a> <span class="note">{len(ds)}</span>')
        lastc = ds[0]
        cut = [d["crs_cutoff"] for d in ds[:10] if d["crs_cutoff"]]
        by_year = {}
        for d in ds:
            y = d["date"][:4]
            by_year.setdefault(y, [0, 0, []])
            by_year[y][0] += 1
            by_year[y][1] += d["invitations"] or 0
            if d["crs_cutoff"]:
                by_year[y][2].append(d["crs_cutoff"])
        yrows = "".join(f'<tr><td>{y}</td><td class="num">{n}</td><td class="num">{fmt(inv)}</td><td class="num">{min(cs) if cs else "–"}</td><td class="num">{max(cs) if cs else "–"}</td></tr>'
                        for y, (n, inv, cs) in sorted(by_year.items(), reverse=True))
        drows = "".join(f'<tr><td class="num">{e(d["id"])}</td><td>{human(d["date"])}</td><td class="note">{e(d["name"])}</td><td class="num">{fmt(d["invitations"])}</td><td class="num"><b>{fmt(d["crs_cutoff"])}</b></td></tr>' for d in ds)
        body = intro(f"Express Entry {label} draws",
                     f'Every {e(label)} round of invitations, {len(ds)} in total since {human(ds[-1]["date"])}. '
                     f'Latest: <b>#{e(lastc["id"])} on {human(lastc["date"])}</b>, CRS {fmt(lastc["crs_cutoff"])}, {fmt(lastc["invitations"])} invitations.',
                     [("/", "VisaTide"), ("/canada/express-entry/draws/", "Express Entry draws")])
        body += f"""<section><div class="wrap grid">
<div class="card"><div class="k">Latest cut-off</div><div class="v">CRS {fmt(lastc["crs_cutoff"])}</div><div class="n">draw #{e(lastc["id"])}, {human(lastc["date"])}</div></div>
<div class="card"><div class="k">Last {len(cut)} draws</div><div class="v">{min(cut) if cut else "–"}–{max(cut) if cut else "–"}</div><div class="n">lowest and highest cut-off, average {round(sum(cut) / len(cut)) if cut else "–"}</div></div>
<div class="card"><div class="k">Invitations in {year}</div><div class="v">{fmt(by_year.get(year, [0, 0])[1])}</div><div class="n">across {by_year.get(year, [0])[0]} draws</div></div>
</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>Cut-off scores over time</h2>
{crs_chart(ds, months=60, autoscale=True)}
<div style="height:28px"></div>
<div class="prose">{ee_comment.text(label, ds, draws, fmt, human, year)}</div>
<div style="height:28px"></div>
<h2>By year</h2>
<div class="tablewrap" style="max-width:720px"><table><thead><tr><th>Year</th><th class="num">Draws</th><th class="num">Invitations</th><th class="num">Lowest cut-off</th><th class="num">Highest cut-off</th></tr></thead><tbody>{yrows}</tbody></table></div>
<div style="height:28px"></div>
<h2>All {e(label)} draws</h2>
<div class="tablewrap"><table><thead><tr><th class="num">#</th><th>Date</th><th>Round name</th><th class="num">Invitations</th><th class="num">CRS cut-off</th></tr></thead><tbody>{drows}</tbody></table></div>
<p class="note">Source: Immigration, Refugees and Citizenship Canada, Express Entry rounds of invitations. Past cut-offs do not predict future ones.</p>
<h2>Other Express Entry programs</h2><!--OTHERCATS-->
<p><a href="/canada/express-entry/crs-calculator/">Calculate your CRS score</a> · <a href="/canada/express-entry/clb-converter/">Convert IELTS, CELPIP or TEF scores to CLB</a> · <a href="/guides/express-entry-{year}-draws-analysis/">Express Entry {year}: what the draws show</a></p>
</div></section>"""
        pages[url] = page(url, f"Express Entry {label} draws: latest CRS {lastc['crs_cutoff']} | VisaTide",
                          f"All {len(ds)} Express Entry {label} draws with CRS cut-offs and invitations. Latest: #{lastc['id']} on {human(lastc['date'])}, CRS {lastc['crs_cutoff']}.", body, "ee")
    for u in [u for u in pages if u.startswith("/canada/express-entry/draws/") and u != "/canada/express-entry/draws/"]:
        others = " · ".join(l for l in cat_links if f'href="{u}"' not in l)
        pages[u] = pages[u].replace("<!--OTHERCATS-->", f"<p>{others}</p>")
    crs.build(pages, page, intro, draws, human)
    clb.build(pages, page, intro, human)
    body = body_main.replace("<!--CATS-->", '<p class="note">Draw history by program: ' + " · ".join(cat_links) + "</p>")

    pages["/canada/express-entry/draws/"] = page("/canada/express-entry/draws/", "Express Entry draws: all rounds and CRS cut-offs | VisaTide",
                                                 f"Every Express Entry draw since 2015 with CRS cut-off scores and invitations. Latest: #{last['id']}, CRS {last['crs_cutoff']} on {human(last['date'])}.",
                                                 body, "ee")
    return last, inv_year, year


# ---------- UK sponsor register ----------

def uk_pages(pages):
    base = DATA / "uk-sponsors"
    hist = list(csv.DictReader((base / "history.csv").open(encoding="utf-8")))
    diffs = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((base / "diffs").glob("*.json"))}
    cur = diffs[hist[-1]["version"]]
    started = hist[0]["version"]
    changes = [d for d in diffs.values() if not d.get("baseline")]

    def ctable(items, cols, cap=500):
        if not items:
            return '<p class="empty">None in this update.</p>'
        more = ""
        if len(items) > cap:
            more = f'<p class="note">Showing the first {cap} of {len(items):,}. The full lists are on the running pages linked above.</p>'
            items = items[:cap]
        head = "".join(f"<th>{c}</th>" for c, _ in cols)
        body = "".join("<tr>" + "".join(f"<td>{e(str(i.get(k) or ''))}</td>" for _, k in cols) + "</tr>" for i in items)
        return f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>{more}'

    for d in changes:
        v = d["version"]
        body = intro(f"UK sponsor register changes: {human(v)}",
                     f'What changed in the Home Office register of licensed sponsors between the {human(d["previous_version"])} and {human(v)} versions.',
                     [("/", "VisaTide"), ("/uk/sponsor-register/", "UK sponsor register")])
        body += f"""<section><div class="wrap">
<div class="grid">
<div class="card"><div class="k">Added</div><div class="v up">{len(d["added"])}</div></div>
<div class="card"><div class="k">Removed</div><div class="v down">{len(d["removed"])}</div></div>
<div class="card"><div class="k">Rating changed</div><div class="v">{len(d["rating_changes"])}</div></div>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Added to the register</h2>
{ctable(d["added"], [("Organisation", "name"), ("Town", "town"), ("Route", "route"), ("Type and rating", "rating")])}</div></section>
<section style="padding-top:0"><div class="wrap"><h2>Removed from the register</h2>
<p class="sub">Removal can mean a licence was revoked, surrendered or expired, or that the organisation changed its name. The register does not say which.</p>
{ctable(d["removed"], [("Organisation", "name"), ("Town", "town"), ("Route", "route"), ("Type and rating", "rating")])}</div></section>
<section style="padding-top:0"><div class="wrap"><h2>Rating changes</h2>
<p class="sub">A move from A to B rating usually means the Home Office found compliance problems; a B-rated sponsor cannot assign new certificates of sponsorship until it follows an action plan.</p>
{ctable(d["rating_changes"], [("Organisation", "name"), ("Town", "town"), ("Route", "route"), ("From", "from"), ("To", "to")])}</div></section>"""
        pages[f"/uk/sponsor-register/changes/{v}/"] = page(f"/uk/sponsor-register/changes/{v}/", f"UK sponsor register changes, {human(v)} | VisaTide",
            f"{len(d['added'])} sponsors added, {len(d['removed'])} removed and {len(d['rating_changes'])} rating changes in the {human(v)} Home Office register of licensed sponsors, with the town and route of each.", body, "uk")

    # ---- running lists across every update: added, removed, downgraded (100 per page, newest first)
    PER = 100
    kinds = [("added", "added", "Sponsors added to the UK register", "Organisations that appeared on the Home Office register of licensed sponsors, newest first.",
              "New UK visa sponsors: organisations added to the sponsor register"),
             ("removed", "removed", "Sponsors removed from the UK register", "Organisations that disappeared from the register, newest first. Removal can mean a licence was revoked, surrendered or expired, or a change of name; the register does not say which.",
              "UK sponsor licences removed: revoked, surrendered or expired"),
             ("downgraded", "rating_changes", "UK sponsors whose rating changed", "Organisations whose licence type or rating changed, newest first. A move from A to B rating usually follows a Home Office compliance check.",
              "UK sponsors downgraded to a B rating and other rating changes")]
    run_counts = {}
    for key, field, h1, lede, title in kinds:
        items = [dict(i, _v=d["version"]) for d in reversed(changes) for i in d.get(field, [])]
        run_counts[key] = len(items)
        total = max(1, -(-len(items) // PER))
        for n in range(1, total + 1):
            url = f"/uk/sponsor-register/{key}/" + ("" if n == 1 else f"page/{n}/")
            chunk = items[(n - 1) * PER:n * PER]
            if key == "downgraded":
                cols = [("Date", "_v"), ("Organisation", "name"), ("Town", "town"), ("Route", "route"), ("From", "from"), ("To", "to")]
            else:
                cols = [("Date", "_v"), ("Organisation", "name"), ("Town", "town"), ("Route", "route"), ("Type and rating", "rating")]
            if chunk:
                head = "".join(f"<th>{c}</th>" for c, _ in cols)
                rows = "".join("<tr>" + "".join(f'<td>{human(i["_v"]) if k == "_v" else e(str(i.get(k) or ""))}</td>' for _, k in cols) + "</tr>" for i in chunk)
                tbl = f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            else:
                tbl = (f'<p class="empty">Tracking started with the {human(started)} register. Entries appear here after the Home Office publishes '
                       f'its next update, usually within one working day.</p>')
            nav = ""
            if total > 1:
                lk = lambda m: f"/uk/sponsor-register/{key}/" + ("" if m == 1 else f"page/{m}/")
                nav = ('<nav class="pager" aria-label="Pages">' + (f'<a href="{lk(n - 1)}">Previous</a>' if n > 1 else "")
                       + f'<span>Page {n} of {total}</span>' + (f'<a href="{lk(n + 1)}">Next</a>' if n < total else "") + "</nav>")
            others = " · ".join(f'<a href="/uk/sponsor-register/{k2}/">{t2.split(":")[0]}</a>' for k2, _, t2, _, _ in kinds if k2 != key)
            body = intro(h1 if n == 1 else f"{h1}: page {n}", lede, [("/", "VisaTide"), ("/uk/sponsor-register/", "UK sponsor register")])
            body += (f'<section><div class="wrap"><p class="sub">{fmt(len(items))} entries since tracking began on {human(started)}. '
                     f'Updated every working day. Also see: {others} · <a href="/uk/sponsor-register/changes.xml">RSS feed</a></p>'
                     f'{tbl}{nav}<p class="note">Source: Home Office, Register of licensed sponsors: workers (GOV.UK), Open Government Licence v3.0. '
                     f'Check the current register before relying on an entry.</p></div></section>')
            pages[url] = page(url, f"{title}{'' if n == 1 else f' (page {n})'} | VisaTide",
                              f"{fmt(len(items))} entries since {human(started)}. {lede[:110]}", body, "uk")

    # ---- RSS feed of updates
    items_xml = "".join(
        f"<item><title>UK sponsor register {human(d['version'])}: +{len(d['added'])} added, −{len(d['removed'])} removed, {len(d['rating_changes'])} rating changes</title>"
        f"<link>{SITE}/uk/sponsor-register/changes/{d['version']}/</link><guid>{SITE}/uk/sponsor-register/changes/{d['version']}/</guid>"
        f"<pubDate>{datetime.strptime(d['version'], '%Y-%m-%d').strftime('%a, %d %b %Y 12:00:00 +0000')}</pubDate></item>"
        for d in list(reversed(changes))[:60])
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>UK sponsor register changes | VisaTide</title>'
           f"<link>{SITE}/uk/sponsor-register/</link><description>Sponsors added, removed and re-rated in each Home Office register update.</description>{items_xml}</channel></rss>\n")
    (DIST / "uk" / "sponsor-register").mkdir(parents=True, exist_ok=True)
    (DIST / "uk" / "sponsor-register" / "changes.xml").write_text(rss, encoding="utf-8")

    ux = uk_sponsors.build(pages, page, intro, fmt, human, DATA, DIST, cur["version"], THIN)
    routes = sorted(cur["routes"].items(), key=lambda kv: -kv[1])
    mx = routes[0][1]
    route_bars = '<div class="bars">' + "".join(
        f'<div class="bar" style="grid-template-columns:minmax(140px,300px) 1fr 76px"><span>{e(k)}</span><span><b style="width:{v / mx * 100:.1f}%"></b></span><span class="num">{fmt(v)}</span></div>'
        for k, v in routes if v >= 50) + "</div>"
    if changes:
        log = "".join(f'<tr><td><a href="/uk/sponsor-register/changes/{d["version"]}/">{human(d["version"])}</a></td><td class="num up">+{len(d["added"])}</td>'
                      f'<td class="num down">−{len(d["removed"])}</td><td class="num">{len(d["rating_changes"])}</td><td class="num">{fmt(d["organisations"])}</td></tr>'
                      for d in reversed(changes))
        log = f'<div class="tablewrap"><table><thead><tr><th>Register version</th><th class="num">Added</th><th class="num">Removed</th><th class="num">Rating changes</th><th class="num">Organisations</th></tr></thead><tbody>{log}</tbody></table></div>'
    else:
        log = (f'<p class="empty">Tracking started with the {human(started)} register. The first list of changes will appear here '
               f'after the Home Office publishes its next update, usually within one working day.</p>')
    body = intro("UK visa sponsor list: search every licensed sponsor",
                 f'Check whether a UK company can sponsor a work visa. Search all {fmt(ux["orgs"])} organisations on the Home Office register of licensed sponsors, including Skilled Worker (formerly Tier 2) sponsors, and see who was added, removed or downgraded. '
                 f'Current version: <b>{human(cur["version"])}</b>.', [("/", "VisaTide"), ("/uk/sponsor-register/", "UK")])
    body += f"""<section><div class="wrap">
<div class="grid">
<div class="card"><div class="k">Licensed organisations</div><div class="v">{fmt(cur["organisations"])}</div><div class="n">{fmt(cur["rows"])} licences across all routes</div></div>
<div class="card"><div class="k">Skilled Worker licences</div><div class="v">{fmt(cur["routes"].get("Skilled Worker"))}</div><div class="n">the largest route by far</div></div>
<div class="card"><div class="k">Tracking since</div><div class="v" style="font-size:26px;margin-top:8px">{human(started)}</div><div class="n">{len(changes)} updates compared so far</div></div>
</div></div></section>
<section style="padding-top:0"><div class="wrap">
<h2>Is this company a licensed sponsor?</h2>
<p class="sub">Search all {fmt(ux["orgs"])} organisations on the register by any word in their name.</p>
{ux["search_box"]}{ux["search_results"]}
<div style="height:32px"></div>
<div class="grid">
<a class="card" href="/uk/sponsor-register/towns/" style="text-decoration:none;color:inherit"><div class="k">Browse</div><h3 style="margin:6px 0">Sponsors by town</h3><p class="note" style="margin:0">{ux["towns"]} towns and cities with at least 25 licensed sponsors.</p></a>
<a class="card" href="/uk/sponsor-register/removed/" style="text-decoration:none;color:inherit"><div class="k">Changes</div><h3 style="margin:6px 0">Removed sponsors</h3><p class="note" style="margin:0">Licences that left the register since {human(started)}, with dates. Also <span style="text-decoration:underline">added</span> and downgraded lists.</p></a>
<a class="card" href="/uk/sponsor-register/b-rated/" style="text-decoration:none;color:inherit"><div class="k">Compliance</div><h3 style="margin:6px 0">B-rated sponsors</h3><p class="note" style="margin:0">{fmt(ux["brated"])} organisations that cannot assign new certificates for now.</p></a>
</div>
<h3 style="margin-top:28px">Largest towns</h3><p class="note">{ux["top_towns"]}</p>
</div></section>
<section style="padding-top:0"><div class="wrap"><h2>Changes by update</h2>
<p class="sub">Each row compares one version of the register with the previous one. Running lists: <a href="/uk/sponsor-register/added/">added</a> · <a href="/uk/sponsor-register/removed/">removed</a> · <a href="/uk/sponsor-register/downgraded/">rating changes</a> · <a href="/uk/sponsor-register/changes.xml">RSS feed</a></p>{log}</div></section>
<section style="padding-top:0"><div class="wrap"><h2>Licences by route</h2>
<p class="sub">An organisation can hold licences for several routes. Routes with fewer than 50 licences are left out.</p>{route_bars}
<h3 style="margin-top:24px">Sponsors by route</h3><ul>{ux["routes_links"]}</ul>
<p class="note">Source: Home Office, Register of licensed sponsors: workers (GOV.UK), published under the Open Government Licence v3.0.</p></div></section>
<section style="padding-top:0"><div class="wrap prose"><h2>About the UK visa sponsor list</h2>
<h3>What is the UK sponsor list?</h3>
<p>Its official name is the <b>register of licensed sponsors: workers</b>. The Home Office publishes it on GOV.UK and it lists every organisation licensed to sponsor people on the UK’s work routes, with its town, county, rating and the routes it can sponsor. VisaTide copies each new version, currently {cur['organisations']:,} organisations, and keeps the history so you can see who joins and leaves.</p>
<h3>Is Tier 2 the same as the Skilled Worker visa?</h3>
<p>Yes, in practice. The Skilled Worker visa replaced Tier 2 (General) in December 2020, and the register still lists some older licences under the Tier 2 names. To find companies that can sponsor the main work visa, look for the <a href="/uk/sponsor-register/route/skilled-worker/">Skilled Worker route</a>.</p>
<h3>Does a company on the list have to sponsor me?</h3>
<p>No. A licence means the employer <i>can</i> sponsor a worker, not that it will, and most licensed employers do not advertise it. The job also has to be eligible and pay at least the minimum salary: check an offer with the <a href="/uk/skilled-worker-salary-calculator/">Skilled Worker salary calculator</a>, and read <a href="/guides/find-a-uk-visa-sponsor/">how to find a UK visa sponsor and check a job offer</a>.</p>
<h3>What do the A and B ratings mean?</h3>
<p>Most sponsors are A-rated. A sponsor is downgraded to B when the Home Office finds compliance problems; it then works through an action plan and usually cannot assign new certificates of sponsorship until it is A-rated again. See the current <a href="/uk/sponsor-register/b-rated/">list of B-rated sponsors</a>.</p>
<h3>Is there a list of Scale-up visa sponsors?</h3>
<p>Yes. Companies that can sponsor the Scale-up visa appear on the same register under the Scale-up route: see <a href="/uk/sponsor-register/route/scale-up/">Scale-up visa sponsors</a>.</p>
<h3>Where can I get the official file?</h3>
<p>The Home Office publishes the register as a CSV file on <a href="https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers" rel="noopener">GOV.UK</a>. It is a single large table with no search, which is why this page exists: search by name above, or browse <a href="/uk/sponsor-register/towns/">sponsors by town</a>.</p>
</div></section>{ux["search_js"]}"""
    pages["/uk/sponsor-register/"] = page("/uk/sponsor-register/", f"UK Visa Sponsor List: search {cur['organisations']:,} licensed sponsors (Skilled Worker, Tier 2) | VisaTide",
        f"Search the UK visa sponsor list: {cur['organisations']:,} companies licensed to sponsor Skilled Worker (Tier 2) and other work visas, updated daily from the Home Office register, with sponsors by town and route.", body, "uk")
    return cur, changes



def line_chart(points, label, fmtv=lambda v: f"{v:g}", w=1000, h=300):
    """points: list of (YYYY-MM, value). Simple SVG line with month labels."""
    pts = [(m, v) for m, v in points if v is not None]
    if len(pts) < 2:
        return ""
    L, R, T, B = 64, 40, 14, 34
    lo, hi = 0, max(v for _, v in pts) * 1.1 or 1
    n = len(pts) - 1
    x = lambda i: L + i / n * (w - L - R)
    y = lambda v: T + (hi - v) / (hi - lo) * (h - T - B)
    grid = []
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        grid.append(f'<line x1="{L}" x2="{w - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#E3E9EE"/><text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" font-size="12" fill="#627D98">{fmtv(round(v, 1))}</text>')
    step = max(1, len(pts) // 8)
    for i, (m, _) in enumerate(pts):
        if i % step == 0 or i == n:
            grid.append(f'<text x="{x(i):.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#627D98">{datetime.strptime(m + "-01", "%Y-%m-%d").strftime("%b %Y")}</text>')
    path = " ".join(f'{"M" if i == 0 else "L"}{x(i):.1f},{y(v):.1f}' for i, (_, v) in enumerate(pts))
    dots = "".join(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="3.5" fill="#0B2545"><title>{datetime.strptime(m + "-01", "%Y-%m-%d").strftime("%B %Y")}: {fmtv(v)}</title></circle>' for i, (m, v) in enumerate(pts))
    return (f'<figure class="chart" style="margin:0"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{"".join(grid)}'
            f'<path d="{path}" fill="none" stroke="#13A89E" stroke-width="2.5"/>{dots}</svg></figure>')


def form_slug(form, desc):
    m = re.search(r"\(([^)]+)\)\s*$", desc)
    return (form + ("-" + m.group(1) if m else "")).lower().replace(" ", "-")

# ---------- USCIS monthly ----------

def spark(vals, w=120, h=28):
    pts = [(i, v) for i, v in enumerate(vals) if v is not None]
    if len(pts) < 2:
        return ""
    lo, hi = min(v for _, v in pts), max(v for _, v in pts)
    rng = (hi - lo) or 1
    n = len(vals) - 1 or 1
    path = " ".join(f'{"M" if k == 0 else "L"}{i / n * (w - 4) + 2:.1f},{h - 3 - (v - lo) / rng * (h - 6):.1f}' for k, (i, v) in enumerate(pts))
    lx, ly = pts[-1][0] / n * (w - 4) + 2, h - 3 - (pts[-1][1] - lo) / rng * (h - 6)
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true"><path d="{path}" fill="none" stroke="#13A89E" stroke-width="1.6"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.5" fill="#0B2545"/></svg>')


def month_name(m):
    return datetime.strptime(m + "-01", "%Y-%m-%d").strftime("%B %Y")


def us_pages(pages):
    p = DATA / "us-uscis-monthly" / "monthly.csv"
    if not p.exists():
        return None
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    for r in rows:
        for k in ("received", "approvals", "denials", "pending", "pending_6m"):
            r[k] = int(float(r[k])) if r[k] not in ("", None) else None
        r["avg_months"] = float(r["avg_months"]) if r["avg_months"] not in ("", None) else None
    months = sorted({r["month"] for r in rows})
    latest, prev = months[-1], (months[-2] if len(months) > 1 else None)
    key = lambda r: (r["form"], r["description"])
    by = {}
    for r in rows:
        by.setdefault(key(r), {})[r["month"]] = r
    cur = sorted([r for r in rows if r["month"] == latest], key=lambda r: (r["form"], r["description"]))
    window = months[-24:]

    def short(d):
        m = re.search(r"\(([^)]+)\)\s*$", d)
        return m.group(1) if m else d

    trs = []
    for r in cur:
        hist = by[key(r)]
        pr = hist.get(prev) if prev else None
        dv = (r["avg_months"] - pr["avg_months"]) if pr and pr["avg_months"] is not None and r["avg_months"] is not None else None
        dcell = "" if dv is None else (f'<span class="down">+{dv:.1f}</span>' if dv > 0 else f'<span class="up">{dv:.1f}</span>' if dv < 0 else "0.0")
        share = f'{r["pending_6m"] / r["pending"] * 100:.0f}%' if r["pending"] and r["pending_6m"] is not None else "–"
        trs.append(f'<tr><td><b><a href="/us/uscis/{form_slug(r["form"], r["description"])}/">{e(r["form"])}</a></b><div class="note">{e(r["description"])}</div></td>'
                   f'<td class="num">{fmt(r["received"])}</td><td class="num">{fmt(r["approvals"])}</td><td class="num">{fmt(r["denials"])}</td>'
                   f'<td class="num">{fmt(r["pending"])}<div class="note">{share} over 6 months</div></td>'
                   f'<td class="num"><b>{r["avg_months"] if r["avg_months"] is not None else "–"}</b><div class="note">{dcell}</div></td>'
                   f'<td>{spark([hist.get(m, {}).get("avg_months") for m in window])}</td></tr>')

    def card(form, desc_part, label):
        r = next((x for x in cur if x["form"] == form and desc_part in x["description"]), None)
        if not r:
            return ""
        return (f'<div class="card"><div class="k">{e(label)}</div><div class="v">{r["avg_months"]} months</div>'
                f'<div class="n">average processing time in {month_name(latest)} · {fmt(r["pending"])} pending</div></div>')

    cards = card("N-400", "Naturalization", "Citizenship (N-400)") + card("I-485", "(Employment)", "Employment green card (I-485)") + card("I-130", "Alien Relative", "Family petition (I-130)")
    span = f"{month_name(months[0])} to {month_name(latest)}"
    body = intro("USCIS backlog and processing times, month by month",
                 f"How many applications USCIS received, decided and still has pending for its main forms, with the average time to a decision. "
                 f"Latest month: <b>{month_name(latest)}</b>. History held: {len(months)} monthly reports, {span}. Some months were never published at a findable address, so a few gaps remain.",
                 [("/", "VisaTide"), ("/us/uscis/monthly/", "United States")])
    body += f"""<section><div class="wrap"><div class="grid">{cards}</div></div></section>
<section style="padding-top:0"><div class="wrap">
<h2>All forms in the report, {month_name(latest)}</h2>
<p class="sub">Average processing time is in months, counted from receipt to decision for every case decided that month. The small number below it is the change from {month_name(prev) if prev else "the previous month"}; the line shows the last {len(window)} reports.</p>
<div class="tablewrap"><table><thead><tr><th>Form</th><th class="num">Received</th><th class="num">Approved</th><th class="num">Denied</th><th class="num">Pending</th><th class="num">Avg. months</th><th>Trend</th></tr></thead>
<tbody>{"".join(trs)}</tbody></table></div>
<p class="note">Source: USCIS, Application Processing Data reported monthly to Congress under the Consolidated Appropriations Act, 2022. USCIS notes that pending counts can’t be derived from earlier months because of transfers and administrative closures, and that its averages can differ from the processing times shown elsewhere on uscis.gov.</p>
</div></section>"""
    overview = body
    form_links = [(form_slug(x["form"], x["description"]), x["form"], short(x["description"])) for x in cur]
    for r in cur:
        hist = by[key(r)]
        ms = sorted(hist)
        sl = form_slug(r["form"], r["description"])
        other = " · ".join(f'<a href="/us/uscis/{fs}/">{e(f)}{" (" + e(d) + ")" if d and d != f else ""}</a>' for fs, f, d in form_links if fs != sl)
        rel = ('<p>Waiting on a green card? <a href="/us/visa-bulletin/">Check this month’s Visa Bulletin</a> to see whether your priority date is current.</p>'
               if r["form"] in ("I-485", "I-130", "I-360") else "")
        sub = short(r["description"])
        name = f'{r["form"]} ({sub})' if sub != r["description"] else r["form"]
        rows_h = "".join(
            f'<tr><td>{month_name(m)}</td><td class="num">{fmt(hist[m]["received"])}</td><td class="num">{fmt(hist[m]["approvals"])}</td>'
            f'<td class="num">{fmt(hist[m]["denials"])}</td><td class="num">{fmt(hist[m]["pending"])}</td><td class="num"><b>{hist[m]["avg_months"] if hist[m]["avg_months"] is not None else "–"}</b></td></tr>'
            for m in reversed(ms))
        avg = [hist[m]["avg_months"] for m in ms if hist[m]["avg_months"] is not None]
        lo_m = min(ms, key=lambda m: hist[m]["avg_months"] if hist[m]["avg_months"] is not None else 1e9)
        hi_m = max(ms, key=lambda m: hist[m]["avg_months"] if hist[m]["avg_months"] is not None else -1)
        dec = (r["approvals"] or 0) + (r["denials"] or 0)
        rate = f'{(r["approvals"] or 0) / dec * 100:.0f}%' if dec else "–"
        def months_ago(m, k):
            y, mo = int(m[:4]), int(m[5:7]) - k
            while mo < 1:
                y, mo = y - 1, mo + 12
            return f"{y:04d}-{mo:02d}"
        read = []
        if dec:
            read.append(f"At the pace of {month_name(latest)}, when USCIS decided {fmt(dec)} {name} cases, the {fmt(r['pending'])} pending cases equal about <b>{r['pending'] / dec:.1f} months of decisions</b>.")
            if r["received"]:
                diff = r["received"] - dec
                read.append(f"USCIS received {fmt(r['received'])} new cases and decided {fmt(dec)}: {fmt(abs(diff))} {'more cases came in than were decided' if diff > 0 else 'more cases were decided than came in'}." if diff else "")
        if r.get("pending_6m") and r["pending"]:
            read.append(f"{r['pending_6m'] / r['pending'] * 100:.0f}% of pending cases had been waiting more than six months.")
        ago = months_ago(latest, 12)
        if ago in hist and hist[ago]["avg_months"] is not None and r["avg_months"] is not None:
            d = r["avg_months"] - hist[ago]["avg_months"]
            read.append(f"A year earlier, in {month_name(ago)}, the average was {hist[ago]['avg_months']} months; it is {abs(d):.1f} months {'longer' if d > 0 else 'shorter'} now." if abs(d) >= 0.05 else f"The average is about the same as a year earlier ({month_name(ago)}).")
        reading = "".join(f"<li>{x}</li>" for x in read if x)
        reading = f"""<h2>Reading the {name} numbers</h2>
<ul>{reading}</ul>
<p>The average here looks back: it is how long the cases decided that month took, from receipt to decision. It is not the wait for a case filed today, which depends on whether the backlog is growing or shrinking. USCIS publishes a separate estimate for each form and office on its processing-times page; if your case has been pending longer than the time listed there, you can send USCIS a case inquiry.</p>""" if reading else ""
        body = intro(f"{name} processing time and backlog",
                     f'{e(r["description"])}. USCIS took <b>{r["avg_months"]} months</b> on average to decide these cases in {month_name(latest)}, '
                     f'and <b>{fmt(r["pending"])}</b> were still pending.', [("/", "VisaTide"), ("/us/uscis/monthly/", "USCIS backlog")])
        body += f"""<section><div class="wrap grid">
<div class="card"><div class="k">Average processing time, {month_name(latest)}</div><div class="v">{r["avg_months"]} months</div><div class="n">range in our data: {hist[lo_m]["avg_months"]} ({month_name(lo_m)}) to {hist[hi_m]["avg_months"]} ({month_name(hi_m)})</div></div>
<div class="card"><div class="k">Pending at month end</div><div class="v">{fmt(r["pending"])}</div><div class="n">{fmt(r["pending_6m"])} pending more than six months</div></div>
<div class="card"><div class="k">Decided in {month_name(latest)}</div><div class="v">{fmt(dec)}</div><div class="n">{rate} approved, {fmt(r["received"])} new cases received</div></div>
</div></section>
<section style="padding-top:0"><div class="wrap">
<div class="prose">{reading}</div>
<h2>Average processing time by month</h2><p class="sub">Months from receipt to decision, averaged over every case USCIS decided that month.</p>
{line_chart([(m, hist[m]["avg_months"]) for m in ms], f"Average {name} processing time by month", lambda v: f"{v:g}")}
<div style="height:28px"></div>
<h2>Pending cases by month</h2>
{line_chart([(m, hist[m]["pending"]) for m in ms], f"Pending {name} cases by month", lambda v: f"{int(v):,}")}
<div style="height:28px"></div>
<h2>Every month we hold</h2>
<div class="tablewrap"><table><thead><tr><th>Month</th><th class="num">Received</th><th class="num">Approved</th><th class="num">Denied</th><th class="num">Pending</th><th class="num">Avg. months</th></tr></thead><tbody>{rows_h}</tbody></table></div>
<p class="note">Source: USCIS, Application Processing Data reported monthly to Congress. These are averages for cases decided in each month, not a prediction for any single case; individual cases can take much longer or shorter. Some months were never published at a findable address and are missing.</p>
<h2>Other USCIS forms</h2><p>{other}</p>
{rel}<p><a href="https://egov.uscis.gov/processing-times/" rel="noopener">USCIS processing times by form and office</a> · <a href="/guides/uscis-processing-times-explained/">How to read USCIS processing times</a> · <a href="/us/uscis/monthly/">All forms, month by month</a></p>
</div></section>"""
        pages[f"/us/uscis/{sl}/"] = page(f"/us/uscis/{sl}/", f"{name} processing time: {r['avg_months']} months ({month_name(latest)}) | VisaTide",
            f"How long USCIS takes to decide {name}: {r['avg_months']} months on average in {month_name(latest)}, {fmt(r['pending'])} pending. Monthly history since {month_name(ms[0])}.", body, "us")

    pages["/us/uscis/monthly/"] = page("/us/uscis/monthly/", f"USCIS backlog and processing times by month ({month_name(latest)}) | VisaTide",
        f"Monthly USCIS data for I-130, I-485, I-765, N-400 and more: received, approved, denied, pending and average processing time. Latest: {month_name(latest)}.", overview, "us")
    return {"latest": latest, "cur": cur}


def datasets():
    """schema.org Dataset descriptions for the main data pages, dated from the data files themselves."""
    def load(*p):
        f = DATA.joinpath(*p)
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    draws = load("ca-express-entry", "draws.json") or []
    dates = sorted(d["date"] for d in draws if d.get("date"))
    spons = load("uk-sponsors", "state.json")
    rates = load("uk-going-rates", "latest.json")
    uscis = load("us-uscis-monthly", "state.json")
    vb = sorted(f.stem for f in (DATA / "us-visa-bulletin").glob("*.json"))
    DATASETS.update({
        "/canada/express-entry/draws/": {
            "name": "Express Entry rounds of invitations (all draws since 2015)",
            "description": "Every Express Entry round of invitations published by Immigration, Refugees and Citizenship Canada: draw date, program or category, number of invitations, minimum CRS score, tie-breaking rule and the CRS score distribution of the pool.",
            "sources": ["https://www.canada.ca/en/immigration-refugees-citizenship/corporate/mandate/policies-operational-instructions-agreements/ministerial-instructions/express-entry-rounds.html"],
            "license": seo.OGL_CA, "spatialCoverage": "Canada", "keywords": ["Express Entry", "CRS cut-off", "Canada immigration", "IRCC"],
            "temporalCoverage": f"{dates[0]}/{dates[-1]}" if dates else "", "dateModified": dates[-1] if dates else "",
            "variableMeasured": ["Invitations to apply", "Minimum CRS score"]},
        "/uk/sponsor-register/": {
            "name": "UK register of licensed sponsors: workers and temporary workers",
            "description": "The Home Office register of organisations licensed to sponsor workers and temporary workers in the UK, with each sponsor's town, county, rating and visa routes, updated whenever the Home Office publishes a new list and kept with a history of additions and removals.",
            "sources": ["https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers"] + ([spons["source"]] if spons.get("source") else []),
            "license": seo.OGL_UK, "spatialCoverage": "United Kingdom", "keywords": ["UK visa sponsors", "Skilled Worker", "licensed sponsors", "Home Office"],
            "dateModified": spons.get("version", "")},
        "/uk/going-rates/": {
            "name": "UK Skilled Worker going rates by occupation code",
            "description": "Going rates for Skilled Worker visa occupations from Appendix Skilled Occupations of the UK Immigration Rules (Table 1 and Table 1a), by SOC 2020 occupation code, with the general salary threshold used by the VisaTide salary calculator.",
            "sources": [rates.get("source") or "https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-skilled-occupations"],
            "license": seo.OGL_UK, "spatialCoverage": "United Kingdom", "keywords": ["going rates", "Skilled Worker salary", "SOC 2020", "UK immigration"],
            "dateModified": rates.get("updated", ""), "variableMeasured": ["Going rate (GBP per year)"]},
        "/us/visa-bulletin/": {
            "name": "U.S. Visa Bulletin final action and filing dates",
            "description": "Monthly final action dates and dates for filing from the U.S. Department of State Visa Bulletin for family- and employment-based green card categories, by chargeability country, kept month by month.",
            "sources": ["https://travel.state.gov/content/travel/en/legal/visa-law0/visa-bulletin.html"],
            "license": seo.PD_US, "spatialCoverage": "United States", "keywords": ["Visa Bulletin", "priority date", "green card", "final action date"],
            "dateModified": (vb[-1] + "-01") if vb else ""},
        "/us/uscis/monthly/": {
            "name": "USCIS monthly pending, received and completed cases by form",
            "description": "USCIS monthly statistics on applications and petitions received, completed and pending, by form type, collected from the USCIS immigration and citizenship data releases.",
            "sources": ["https://www.uscis.gov/tools/reports-and-studies/immigration-and-citizenship-data"],
            "license": seo.PD_US, "spatialCoverage": "United States", "keywords": ["USCIS backlog", "pending cases", "I-485", "I-130"],
            "temporalCoverage": (uscis["months"][0] + "/" + uscis["latest"]) if uscis.get("months") else "",
            "dateModified": (uscis["latest"] + "-01") if uscis.get("latest") else ""},
    })


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(SRC / "assets", DIST / "assets")
    for f in (SRC / "static").glob("*"):
        shutil.copy(f, DIST / f.name)
    datasets()
    _counts = opendata.write(DIST, json.loads((DATA / "ca-express-entry" / "draws.json").read_text(encoding="utf-8")),
                             json.loads((DATA / "uk-going-rates" / "latest.json").read_text(encoding="utf-8")))
    DATASETS["/canada/express-entry/draws/"]["download"] = "/data/express-entry-draws.csv"
    DATASETS["/uk/going-rates/"]["download"] = "/data/uk-going-rates.csv"
    pages = {}
    last, inv_year, year = ee_pages(pages)
    cur, changes = uk_pages(pages)
    us = us_pages(pages)
    vb = visa_bulletin.build(pages, page, intro, human, DATA)
    g = ee_year.guide(json.loads((DATA / "ca-express-entry" / "draws.json").read_text(encoding="utf-8")), CAT, fmt, human)
    if g and all(x['slug'] != g['slug'] for x in guides.GUIDES):
        guides.GUIDES.insert(0, g)
    guides.build(pages, page, intro)
    salary.build(pages, page, intro, human, DATA)
    latest_change = changes[-1] if changes else None
    uk_line = (f'{len(latest_change["added"])} added, {len(latest_change["removed"])} removed and {len(latest_change["rating_changes"])} rating changes in the {human(latest_change["version"])} update.'
               if latest_change else f'Tracking started with the {human(cur["version"])} register; daily changes appear from the next update.')
    n4 = next((r for r in us["cur"] if r["form"] == "N-400"), None) if us else None
    stats = (f'<a href="/canada/express-entry/draws/"><span class="sl">Latest Express Entry cut-off</span><span class="sv">CRS {fmt(last["crs_cutoff"])}<i class="dot"></i></span>'
             f'<span class="sn">draw #{e(last["id"])}, {human(last["date"])}</span></a>'
             f'<a href="/uk/sponsor-register/"><span class="sl">Licensed UK visa sponsors</span><span class="sv">{fmt(cur["organisations"])}</span>'
             f'<span class="sn">register of {human(cur["version"])}</span></a>')
    if n4:
        stats += (f'<a href="/us/uscis/n-400/"><span class="sl">US citizenship (N-400) wait</span><span class="sv">{n4["avg_months"]} months</span>'
                  f'<span class="sn">average, {month_name(us["latest"])}</span></a>')
    home = f"""<section class="intro hero"><div class="wrap">
<h1>Immigration numbers, with the history behind them</h1>
<p>Official sites show today’s figures. VisaTide keeps every version, so you can see how draws, sponsor lists and waiting times move. All data comes from government sources and updates automatically.</p>
<div class="stats">{stats}</div>
</div>{TIDE}</section>
<section style="padding-top:0"><div class="wrap">
<div class="panel feature">
<div><h2>Is this company a licensed UK sponsor?</h2><p class="sub" style="margin-bottom:14px">Search {fmt(cur["organisations"])} organisations on the Home Office register.</p>
<form class="sbox" action="/uk/sponsor-register/search/" role="search"><label for="hq" class="sr">Company name</label><input id="hq" name="q" type="search" placeholder="Company name, e.g. care home"><button type="submit">Search</button></form>
<p class="note" style="margin-top:10px">Got an offer? <a href="/uk/skilled-worker-salary-calculator/">Check the salary against the Skilled Worker rules</a>.</p></div>
<div><h2>What is your CRS score?</h2><p class="sub" style="margin-bottom:14px">Express Entry points with the rules IRCC introduced on 3 November 2026.</p>
<a class="btnlink" href="/canada/express-entry/crs-calculator/">Open the CRS calculator</a> <a class="btnlink" href="/canada/express-entry/clb-converter/" style="margin-left:6px">Convert IELTS or CELPIP to CLB</a></div>
</div></div></section>
<section style="padding-top:8px"><div class="wrap">
<h2>Explore the data</h2><p class="sub">Three countries, each tracked from its official source.</p>
<div class="grid">
<a class="card" href="/canada/express-entry/draws/"><h3>Canada: Express Entry draws</h3><p class="note" style="margin:0">All {fmt(len(json.loads((DATA / "ca-express-entry" / "draws.json").read_text())))} rounds since 2015 with cut-off scores, a page per program, and the pool’s score distribution. {fmt(inv_year)} invitations in {year} so far.</p><span class="go">See draws</span></a>
<a class="card" href="/uk/sponsor-register/"><h3>UK: sponsor register</h3><p class="note" style="margin:0">{uk_line} Browse sponsors by town and visa route, or see who is B-rated.</p><span class="go">See the register</span></a>
{f'<a class="card" href="/us/visa-bulletin/"><h3>US: Visa Bulletin</h3><p class="note" style="margin:0">The {vb["month"]} charts for every family and employment category, with a priority date checker. EB-2 India final action date: {"current" if vb["eb2_india"] == "C" else human(vb["eb2_india"])}.</p><span class="go">See the bulletin</span></a>' if vb else ""}
<a class="card" href="/us/uscis/monthly/"><h3>US: USCIS backlog</h3><p class="note" style="margin:0">{f"Citizenship applications took {n4['avg_months']} months on average in {month_name(us['latest'])}, with {fmt(n4['pending'])} still pending." if n4 else ""} Monthly figures for 11 forms.</p><span class="go">See processing times</span></a>
</div></div></section>"""
    pages["/"] = page("/", "VisaTide: US, UK and Canada immigration data, with history",
                      "Express Entry draws, UK sponsor register changes and more, collected from official sources and tracked over time.", home)

    about = intro("About the data", "Where every number on VisaTide comes from, how it is collected and what it can’t tell you.")
    about += """<section><div class="wrap"><div class="prose">
<h2>Sources</h2>
<p><b>Express Entry draws</b> come from the rounds-of-invitations data that Immigration, Refugees and Citizenship Canada (IRCC) publishes on canada.ca. The pool distribution is the one IRCC reports with each draw.</p>
<p><b>USCIS backlog and processing times</b> come from the monthly Application Processing Data that USCIS reports to Congress and publishes on uscis.gov.</p>
<p><b>Visa Bulletin</b> dates come from the monthly Visa Bulletin published by the U.S. Department of State. Each month’s bulletin is converted from the official PDF, checked against it and published.</p>
<p><b>UK sponsor register</b> data comes from the Home Office “Register of licensed sponsors: workers” on GOV.UK, published under the Open Government Licence v3.0.</p>
<h2>How it is collected</h2>
<p>Automated jobs check each source on a schedule and save every new version. Each version is compared with the one before it to find what changed. If a file looks wrong, for example its columns change or a large share of records disappears at once, nothing is published until a person has checked it.</p>
<h2>What it can’t tell you</h2>
<p>VisaTide shows public government data as published. It does not predict outcomes and is not legal advice. Removal from the sponsor register, for example, can mean a revoked licence, a surrendered licence or a change of name; the register itself does not say which. Always confirm with the official source before acting.</p>
<h2>Who runs VisaTide</h2>
<p>VisaTide is published by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821) that builds data tools under the name Zync AI Labs. The site is edited by Sahir Gür. It is independent: it is not run by, paid by or affiliated with any government agency, law firm or consultancy.</p>
<p>The site exists because immigration figures are published in separate places by separate agencies, and older versions disappear when a new one comes out. We collect the official figures, keep every version, and show what changed, with a link back to the source on each page so you can check it yourself.</p>
<h2>How pages are written</h2>
<p>Tables and charts are generated directly from the official files, so a figure on the site is the figure in the source. The guides and the explanations around the tables are written and reviewed by the editor from the primary sources listed on each page: the Visa Bulletin, USCIS reports, IRCC rounds of invitations, the Home Office register and the Immigration Rules. When a rule or figure cannot be confirmed in an official source, it is left out, not estimated.</p>
<p>The site is free to read and is paid for by advertising. Advertisers have no say in what is published. See the <a href="/editorial-policy/">editorial policy</a> for how updates and corrections work.</p>
<h2>Corrections</h2>
<p>If you spot an error, email <a href="mailto:info@visatide.com">info@visatide.com</a> with the page address and, if you can, a link to the official source. Confirmed errors are fixed, usually within the week.</p>
</div></div></section>"""
    pages["/open-data/"] = page("/open-data/", "Open data: Express Entry draws and UK going rates as CSV | VisaTide",
                                "Download every Express Entry draw since 2015 and the UK Skilled Worker going rates table as free CSV files, with sources and licences.",
                                opendata.page_body(intro, _counts, e), "about")
    pages["/about/"] = page("/about/", "About the data | VisaTide", "Where VisaTide's immigration data comes from: the official sources, how each dataset is collected and updated, who runs the site and the limits of the data.", about, "about")

    privacy = intro("Privacy", "What VisaTide collects about visitors.")
    privacy += """<section><div class="wrap"><div class="prose">
<h2>Who we are</h2>
<p>VisaTide is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom. We are the controller of the personal data described on this page.</p>
<p>VisaTide has no accounts and no forms. Our hosting provider keeps standard server logs (such as IP address and pages requested) for security and to keep the site running.</p>
<h2>Analytics</h2>
<p>We use Google Tag Manager to load Google Analytics, which tells us which pages are read and how visitors find the site. Google may set cookies and process your IP address and device information to do this. See <a href="https://policies.google.com/technologies/partner-sites">how Google uses information from sites that use its services</a>.</p>
<p>Visitors in the United Kingdom, the European Economic Area and Switzerland: analytics and advertising cookies are off by default, and Google receives only cookieless signals. You can also block analytics in any browser with <a href="https://tools.google.com/dlpage/gaoptout">Google’s opt-out add-on</a>.</p>
<h2>Advertising</h2>
<p>VisaTide shows ads served by Google AdSense, which keeps the site free. Google and its partners use cookies to show ads and measure them, and may personalise ads based on your visits to this and other websites. You can turn off personalised ads in <a href="https://adssettings.google.com">Google’s Ad Settings</a>, and learn more in <a href="https://policies.google.com/technologies/ads">how Google uses cookies in advertising</a>.</p>
<p>Visitors in the United Kingdom, the European Economic Area and Switzerland are asked for consent before any advertising or analytics cookies are used.</p>
<h2>Cookies</h2>
<p>The site itself sets no cookies of its own for sign-in or tracking. The cookies you may see come from the two Google services above: Google Analytics (names beginning <code>_ga</code>) and Google advertising cookies. You can delete or block cookies in your browser settings at any time; the site keeps working without them.</p>
<h2>What we do not do</h2>
<p>We do not sell personal data, we do not build profiles of visitors, and we do not ask for your name, email address or any document to use the site. If you email us, we use your address only to reply.</p>
<h2>Where data is processed</h2>
<p>The site is hosted by Hostinger. Google processes analytics and advertising data on its own servers, which may be outside the United Kingdom and the European Economic Area, under the safeguards described in Google’s own privacy policy.</p>
<h2>Your rights</h2>
<p>Under UK and EU data protection law you can ask for a copy of the personal data we hold about you, ask us to correct or delete it, and object to or restrict its use. Because the site has no accounts, we normally hold nothing that identifies you unless you have emailed us. To make a request, write to <a href="mailto:info@visatide.com">info@visatide.com</a>. You also have the right to complain to your data protection authority; in the United Kingdom that is the Information Commissioner’s Office (ico.org.uk).</p>
<h2>Children</h2>
<p>The site is written for adults and is not directed at children.</p>
<h2>Changes to this page</h2>
<p>If the way the site handles data changes, this page is updated first. Last updated 24 December 2026.</p>
<p>Questions: <a href="mailto:info@visatide.com">info@visatide.com</a>.</p>
</div></div></section>"""
    pages["/privacy/"] = page("/privacy/", "Privacy policy | VisaTide", "What VisaTide collects about visitors, the cookies Google sets for analytics and ads, and your data protection rights.", privacy)

    # ---- trust pages
    contact = intro("Contact", "How to reach the people behind VisaTide.", [("/", "VisaTide"), ("/contact/", "Contact")])
    contact += """<section><div class="wrap prose">
<p>VisaTide is an independent site published by ZAL Enterprise Ltd (Zync AI Labs) and edited by Sahir Gür (<a href="https://sahirgur.com/">sahirgur.com</a>). It is not affiliated with any government agency.</p>
<h2>Email</h2><p><a href="mailto:info@visatide.com">info@visatide.com</a>. We read every message and usually reply within two working days.</p>
<h2>Corrections</h2><p>If a number, rule or link on the site is wrong or out of date, please tell us the page address and what you found, with a link to the official source if you have one. We check every report against the source and fix confirmed errors, usually the same week.</p>
<h2>What we cannot help with</h2><p>We cannot give advice on individual cases, file applications or contact agencies on your behalf. For that, please speak to a qualified professional.</p>
<h2>Company details</h2>
<p>VisaTide is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom.</p>
</div></section>"""
    terms = intro("Terms of use", "The rules for using VisaTide.", [("/", "VisaTide"), ("/terms/", "Terms of use")])
    terms += """<section><div class="wrap prose">
<p>These terms apply to everyone who uses visatide.com (the “site”). The site is published by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821), registered office 128 City Road, London, EC1V 2NX, United Kingdom. By using the site you agree to these terms.</p>
<h2>What the site is</h2>
<p>VisaTide publishes public government data and explanations of official rules. It is general information. It is not legal, immigration, tax or other professional advice, and using the site does not create a client or advisory relationship with us.</p>
<h2>Accuracy</h2>
<p>We take care to copy official data correctly and to keep it current, and every page links to its source. Even so, official sources change, sometimes without notice, and mistakes can happen. The official source always prevails over this site. Check it, or ask a qualified professional, before you make a decision that matters.</p>
<h2>Using the content</h2>
<p>You may read, link to, quote and share pages of the site for personal or professional use, with a link back to the page. The underlying government data remains subject to the terms of the agency that published it. Our own text, charts, design and code belong to ZAL Enterprise Ltd. Please do not copy the site in bulk, republish it as your own, or load it with automated tools in a way that disrupts it.</p>
<h2>Calculators and tools</h2>
<p>The calculators and checkers on the site give estimates from the published rules and the values you enter. They are aids to understanding, not decisions by any authority.</p>
<h2>Advertising and links</h2>
<p>The site shows advertising served by Google and links to official and other third-party websites. We do not control those sites or adverts and are not responsible for their content.</p>
<h2>Liability</h2>
<p>The site is provided free of charge and “as is”. To the extent the law allows, ZAL Enterprise Ltd is not liable for loss or damage arising from use of, or reliance on, the site. Nothing in these terms limits liability that cannot be limited by law.</p>
<h2>Privacy</h2>
<p>How we handle visitor data is set out in the <a href="/privacy/">privacy policy</a>.</p>
<h2>Changes and governing law</h2>
<p>We may update these terms; the date below shows the latest version. These terms are governed by the law of England and Wales. Last updated 24 December 2026.</p>
<p>Questions: <a href="mailto:info@visatide.com">info@visatide.com</a>.</p>
</div></section>"""
    pages["/terms/"] = page("/terms/", "Terms of use | VisaTide", "The terms for using VisaTide: what the site is, how its content may be used, accuracy and liability.", terms)
    pages["/contact/"] = page("/contact/", "Contact VisaTide: email and corrections", "How to contact VisaTide, report a correction or an out-of-date figure, and the company details of the publisher.", contact)
    ed = intro("Editorial policy", "How VisaTide collects, checks and updates the information it publishes.", [("/", "VisaTide"), ("/editorial-policy/", "Editorial policy")])
    ed += """<section><div class="wrap prose">
<h2>What we publish</h2><p>Immigration data for the United States, Canada and the United Kingdom, presented as tables, charts and calculators, and guides that explain how to read it.</p>
<h2>Where the information comes from</h2><p>All data comes from government publications: the U.S. Department of State (Visa Bulletin), USCIS (processing and receipt data), Immigration, Refugees and Citizenship Canada (Express Entry rounds) and the UK Home Office (register of licensed sponsors). Each page names its source and links to it. When sources disagree, we follow the official one and say so.</p>
<h2>How it is kept current</h2><p>Automated jobs check each source on its publication schedule, from every working day for the UK sponsor register to monthly for the Visa Bulletin. New data is validated before publishing, and failed checks leave the previous data in place. Pages that explain rules show the date they were last reviewed.</p>
<h2>Independence</h2><p>The site is funded by advertising. Advertisers and companies mentioned on the site have no say over what we publish, nobody pays to be listed, and we do not accept payment for links or reviews.</p>
<h2>Corrections</h2><p>We fix confirmed errors as soon as we can and do not hide them. To report one, see the <a href="/contact/">contact page</a>.</p>
<h2>Not professional advice</h2><p>Everything on the site is general information to help you understand official data and rules. It is not legal, tax or professional advice for your situation.</p>
</div></section>"""
    pages["/editorial-policy/"] = page("/editorial-policy/", "Editorial policy | VisaTide", "How VisaTide collects, checks, updates and corrects the immigration data and guides it publishes, and how to report an error or an out-of-date figure.", ed)

    nf = intro("Page not found", 'The address may have changed. Try the <a href="/" style="color:#fff">home page</a>.')
    pages["/404.html"] = page("/404.html", "Page not found | VisaTide", "Page not found.", nf)

    for path, content in pages.items():
        out = DIST / "404.html" if path == "/404.html" else DIST / path.strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")
    urls = [p for p in pages if p != "/404.html" and not noindex(p)]
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                      "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text("User-agent: *\n" + ("Allow: /\n" if INDEX else "Disallow:\n") + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"pages: {len(pages)}")


if __name__ == "__main__":
    build()
