"""UK sponsor register pages: towns, routes, B-rated sponsors and a word search.

Called from site/build.py with its page() and intro() helpers.
Lists are paginated (PER_PAGE rows) so no page shows thousands of rows.
"""
import csv, gzip, html, json, re, unicodedata
from collections import Counter, defaultdict

e = html.escape
MIN_TOWN = 25          # organisations needed for a town page
INDEX_TOWN = 300       # smaller town pages are plain lists: kept for visitors, noindex
PER_PAGE = 100         # rows per list page
BASE = "/uk/sponsor-register"
STOP = {"ltd", "limited", "the", "and", "of", "plc", "llp", "uk", "co", "ta", "a", "an", "for"}


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "other"


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def nice_town(variants):
    good = [v for v, _ in variants.most_common() if v and not v.isupper()]
    if good:
        return good[0]
    v = variants.most_common(1)[0][0]
    return v.title() if v else "Not stated"


def rating(r):
    m = re.search(r"\((.*)\)", r)
    inner = re.sub(r"\s+", " ", (m.group(1) if m else r).replace("rating", "")).strip(" :")
    if inner.startswith("B"):
        return "B"
    return inner or r


def first_letter(name):
    n = re.sub(r"^the ", "", norm(name))
    return n[:1].upper() if n[:1].isalpha() else "#"


def load(data_dir):
    rows = list(csv.DictReader(gzip.open(data_dir / "uk-sponsors" / "latest.csv.gz", "rt", encoding="utf-8")))
    orgs, town_names = {}, defaultdict(Counter)
    for r in rows:
        clean = re.sub(r"\s+", " ", r["town"]).strip(" ,.;:-")
        tkey = slug(clean)  # "London", "LONDON" and "London," are one town
        town_names[tkey][clean] += 1
        o = orgs.setdefault((r["name"].casefold(), tkey), {"name": r["name"], "tkey": tkey, "routes": [], "ratings": set()})
        o["routes"].append(r["route"])
        o["ratings"].add(rating(r["rating"]))
    towns = {k: nice_town(v) for k, v in town_names.items()}
    out = []
    for o in orgs.values():
        o["town"] = towns[o["tkey"]]
        o["routes"] = sorted(set(o["routes"]))
        out.append(o)
    out.sort(key=lambda o: (re.sub(r"^the ", "", norm(o["name"])), o["town"]))
    return out, towns


def rows_html(orgs, show_town):
    return "".join(
        f'<tr><td>{e(o["name"])}</td>' + (f'<td>{e(o["town"])}</td>' if show_town else "") +
        f'<td class="note">{e("; ".join(o["routes"]))}</td><td>{e(", ".join(sorted(o["ratings"])))}</td></tr>' for o in orgs)


def pager(url, n, total_pages, letters):
    href = lambda p: url if p == 1 else f"{url}{p}/"
    nums = sorted({1, total_pages, n - 2, n - 1, n, n + 1, n + 2} & set(range(1, total_pages + 1)))
    parts, prev = [], 0
    for p in nums:
        if p - prev > 1:
            parts.append('<span class="note">…</span>')
        parts.append(f'<b aria-current="page">{p}</b>' if p == n else f'<a href="{href(p)}">{p}</a>')
        prev = p
    nav = ""
    if total_pages > 1:
        nav = ('<nav class="pager" aria-label="Pages">' + (f'<a href="{href(n - 1)}" rel="prev">Previous</a>' if n > 1 else "") +
               " ".join(parts) + (f'<a href="{href(n + 1)}" rel="next">Next</a>' if n < total_pages else "") + "</nav>")
    jump = ""
    if letters and total_pages > 3:
        jump = '<p class="note letters">Jump to: ' + " ".join(f'<a href="{href(p)}">{l}</a>' for l, p in letters) + "</p>"
    return nav, jump


NOTE = ('<p class="note">Being on the register means the Home Office has licensed the organisation to sponsor workers on the routes shown. '
        'It does not mean the organisation is hiring or will sponsor you. Source: Home Office, Register of licensed sponsors: workers, '
        'published on GOV.UK under the Open Government Licence v3.0.</p>')


def list_pages(pages, page, intro, url, title, desc, lede, crumbs, orgs, show_town, head_html=""):
    """Write url (page 1) and url/2/, url/3/ ... with PER_PAGE rows each."""
    total = max(1, -(-len(orgs) // PER_PAGE))
    letters, seen = [], set()
    for i, o in enumerate(orgs):
        l = first_letter(o["name"])
        if l not in seen:
            seen.add(l)
            letters.append((l, i // PER_PAGE + 1))
    th = "<th>Organisation</th>" + ("<th>Town</th>" if show_town else "") + "<th>Routes</th><th>Rating</th>"
    for n in range(1, total + 1):
        chunk = orgs[(n - 1) * PER_PAGE: n * PER_PAGE]
        nav, jump = pager(url, n, total, letters)
        pu = url if n == 1 else f"{url}{n}/"
        span = f"{(n - 1) * PER_PAGE + 1:,}–{(n - 1) * PER_PAGE + len(chunk):,} of {len(orgs):,}"
        t = title if n == 1 else f"{title} (page {n})"
        body = intro(t, lede, crumbs)
        body += (f'<section>{head_html if n == 1 else ""}<div class="wrap">{jump}<p class="note">Showing {span}, A to Z. '
                 f'<a href="{BASE}/search/">Search by name</a> to find one organisation.</p>'
                 f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{rows_html(chunk, show_town)}</tbody></table></div>'
                 f'{nav}{NOTE}</div></section>')
        pages[pu] = page(pu, f"{t} | VisaTide", desc if n == 1 else f"{desc} Page {n} of {total}.", body, "uk")


SEARCH_BOX = """<form class="sbox" action="{base}/search/" role="search">
<label for="s" class="sr">Search licensed sponsors</label>
<input id="s" name="q" type="search" autocomplete="off" placeholder="Company name, e.g. Barclays or care home">
<button type="submit">Search</button>
</form>"""

RESULTS = """<p id="sc" class="note" role="status" style="margin-top:16px"></p>
<div class="tablewrap" id="sw" hidden><table><thead><tr><th>Organisation</th><th>Town</th><th>Routes</th><th>Rating</th></tr></thead><tbody id="sr"></tbody></table></div>
<button type="button" id="more" class="morebtn" hidden>Show 25 more</button>"""

SEARCH_JS = """<script>
(function(){var f=document.querySelector('.sbox'),i=document.getElementById('s'),c=document.getElementById('sc'),w=document.getElementById('sw'),b=document.getElementById('sr'),m=document.getElementById('more');
if(!c||!f)return;var meta=null,cache={},hits=[],shown=0,STOP=__STOP__;
function norm(s){return s.normalize('NFKD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();}
function esc(s){return String(s).replace(/[&<>"]/g,function(x){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[x];});}
function get(u){return cache[u]?Promise.resolve(cache[u]):fetch(u).then(function(r){return r.ok?r.json():[];}).then(function(d){cache[u]=d;return d;});}
function render(){var part=hits.slice(shown,shown+25);b.insertAdjacentHTML('beforeend',part.map(function(r){return '<tr><td>'+esc(r[0])+'</td><td>'+esc(meta.towns[r[1]])+'</td><td class="note">'+esc(r[2].map(function(x){return meta.routes[x];}).join('; '))+'</td><td>'+esc(r[3])+'</td></tr>';}).join(''));shown+=part.length;m.hidden=shown>=hits.length;}
function run(q){var words=norm(q).split(' ').filter(function(x){return x.length>1&&STOP.indexOf(x)<0;});b.innerHTML='';shown=0;m.hidden=true;
if(!words.length||words.join('').length<2){w.hidden=true;c.textContent=q.trim()?'Type at least two letters of the company name.':'';return;}
var lead=words.slice().sort(function(a,b){return b.length-a.length;})[0];c.textContent='Searching…';
Promise.all([meta?Promise.resolve(meta):get('/data/sponsors/meta.json'),get('/data/sponsors/'+lead.slice(0,2)+'.json')]).then(function(r){meta=r[0];
hits=r[1].filter(function(x){var nw=norm(x[0]).split(' ');return words.every(function(q){return nw.some(function(t){return t.indexOf(q)===0;});});});
w.hidden=!hits.length;c.textContent=hits.length?hits.length.toLocaleString()+' licensed sponsor'+(hits.length>1?'s':'')+' match “'+q.trim()+'”.':'No licensed sponsor matches “'+q.trim()+'”. Check the spelling or try the company’s legal name.';render();})
.catch(function(){c.textContent='Search could not load. Check your connection and try again.';});}
m.addEventListener('click',render);
f.addEventListener('submit',function(ev){if(!document.getElementById('sw'))return;ev.preventDefault();history.replaceState(null,'','?q='+encodeURIComponent(i.value));run(i.value);});
var t;i.addEventListener('input',function(){clearTimeout(t);t=setTimeout(function(){run(i.value);},250);});
var p=new URLSearchParams(location.search).get('q');if(p){i.value=p;run(p);}})();
</script>"""


def build(pages, page, intro, fmt, human, data_dir, dist, version, thin=None):
    orgs, towns = load(data_dir)
    vtxt = human(version)
    by_town = defaultdict(list)
    for o in orgs:
        by_town[o["tkey"]].append(o)
    big = sorted(((len(v), k) for k, v in by_town.items() if len(v) >= MIN_TOWN and k != "other"), reverse=True)
    town_url = {k: f"{BASE}/town/{k}/" for _, k in big}
    crumbs = [("/", "VisaTide"), (BASE + "/", "UK sponsor register")]
    route_tot = defaultdict(int)
    for o in orgs:
        for r in o["routes"]:
            route_tot[r] += 1
    nat_b = sum(1 for o in orgs if "B" in o["ratings"])

    for n, k in big:
        name, lst = towns[k], by_town[k]
        sw = sum(1 for o in lst if "Skilled Worker" in o["routes"])
        b = sum(1 for o in lst if "B" in o["ratings"])
        rank = next(i for i, (_, kk) in enumerate(big, 1) if kk == k)
        if n < INDEX_TOWN and thin is not None:
            thin.add(town_url[k])
        extra = ""
        if n >= INDEX_TOWN:
            rc = defaultdict(int)
            for o in lst:
                for r in o["routes"]:
                    rc[r] += 1
            rrows = "".join(f'<tr><td>{e(r)}</td><td class="num">{fmt(c)}</td><td class="num">{c / n * 100:.0f}%</td><td class="num">{c / route_tot[r] * 100:.1f}%</td></tr>'
                            for r, c in sorted(rc.items(), key=lambda x: -x[1]))
            one = sum(1 for o in lst if len(o["routes"]) == 1)
            extra = (f'<div class="wrap" style="margin-bottom:28px"><h2>{e(name)} at a glance</h2>'
                     f'<p>{e(name)} ranks <b>#{rank}</b> of {len(big)} UK towns and cities by number of licensed sponsors, with {n / len(orgs) * 100:.1f}% of all organisations on the register. '
                     f'{one / n * 100:.0f}% of its sponsors are licensed for a single route; the rest can sponsor on two or more. '
                     f'{"None of them is" if b == 0 else f"{fmt(b)} ({b / n * 100:.1f}%) are"} B-rated, compared with {nat_b / len(orgs) * 100:.1f}% nationally.</p>'
                     f'<h3>Sponsors by visa route</h3><div class="tablewrap" style="max-width:760px"><table><thead><tr><th>Route</th><th class="num">Sponsors</th><th class="num">Share here</th><th class="num">Share of UK total</th></tr></thead>'
                     f'<tbody>{rrows}</tbody></table></div><p class="note">An organisation can hold more than one route, so shares add up to more than 100%.</p></div>')
        cards = (f'<div class="wrap grid" style="margin-bottom:28px"><div class="card"><div class="k">Licensed organisations</div><div class="v">{fmt(n)}</div><div class="n">in {e(name)}</div></div>'
                 f'<div class="card"><div class="k">Licensed for Skilled Worker</div><div class="v">{fmt(sw)}</div><div class="n">{sw / n * 100:.0f}% of them</div></div>'
                 f'<div class="card"><div class="k">B-rated</div><div class="v">{fmt(b)}</div><div class="n">cannot assign new certificates until compliant</div></div></div>') + extra
        list_pages(pages, page, intro, town_url[k], f"Visa sponsors in {name}: {fmt(n)} licensed organisations",
                   f"All {fmt(n)} Home Office licensed visa sponsors in {name}, with routes and ratings. Updated {vtxt}.",
                   f"Every organisation in {e(name)} on the Home Office register of licensed sponsors, version {vtxt}.", crumbs, lst, False, head_html=cards)

    trs = "".join(f'<tr><td><a href="{town_url[k]}">{e(towns[k])}</a></td><td class="num">{fmt(n)}</td></tr>' for n, k in big)
    body = intro("UK visa sponsors by town", f"Towns and cities with at least {MIN_TOWN} licensed sponsors on the Home Office register, version {vtxt}.", crumbs)
    body += f'<section><div class="wrap"><div class="tablewrap" style="max-width:640px"><table><thead><tr><th>Town</th><th class="num">Licensed organisations</th></tr></thead><tbody>{trs}</tbody></table></div>{NOTE}</div></section>'
    pages[f"{BASE}/towns/"] = page(f"{BASE}/towns/", "UK visa sponsors by town and city | VisaTide",
                                   f"Licensed UK visa sponsors in {len(big)} towns and cities, from the Home Office register of licensed sponsors, with the number of sponsors in each place.", body, "uk")

    by_route = defaultdict(list)
    for o in orgs:
        for r in o["routes"]:
            by_route[r].append(o)
    route_url = {}
    for r, lst in sorted(by_route.items(), key=lambda kv: -len(kv[1])):
        if len(lst) < 5:
            continue
        url = f"{BASE}/route/{slug(r)}/"
        route_url[r] = url
        tc = Counter(o["tkey"] for o in lst)
        top = "".join(f'<tr><td>{f"<a href={chr(34)}{town_url[k]}{chr(34)}>{e(towns[k])}</a>" if k in town_url else e(towns[k] or "Not stated")}</td><td class="num">{fmt(n)}</td></tr>' for k, n in tc.most_common(10))
        head = f'<div class="wrap" style="margin-bottom:28px"><h2>Where they are</h2><div class="tablewrap" style="max-width:560px"><table><thead><tr><th>Town</th><th class="num">Sponsors</th></tr></thead><tbody>{top}</tbody></table></div></div>'
        list_pages(pages, page, intro, url, f"{r} sponsors in the UK: {fmt(len(lst))} licensed organisations",
                   f"All {fmt(len(lst))} Home Office licensed sponsors for the {r} route and the towns with the most of them, from the register dated {vtxt}.",
                   f"Organisations licensed to sponsor workers on the {e(r)} route. Register version {vtxt}.", crumbs, lst, True, head_html=head)

    brated = [o for o in orgs if "B" in o["ratings"]]
    head = ('<div class="wrap"><div class="prose" style="margin-bottom:24px"><p>The Home Office downgrades a sponsor to a B rating when it finds compliance problems. '
            'A B-rated sponsor must follow an action plan and cannot assign new certificates of sponsorship until it is back to an A rating. '
            'If the action plan is not completed, the licence can be revoked.</p></div></div>')
    list_pages(pages, page, intro, f"{BASE}/b-rated/", f"B-rated UK visa sponsors ({fmt(len(brated))})",
               f"All {fmt(len(brated))} B-rated organisations on the Home Office sponsor register, with town and route. Updated {vtxt}.",
               f"Organisations on the register that currently hold a B rating. Register version {vtxt}.", crumbs, brated, True, head_html=head)

    # Search index: one shard per first two characters of every meaningful word in the name.
    town_list = sorted({o["town"] for o in orgs})
    tix = {t: i for i, t in enumerate(town_list)}
    route_list = sorted(by_route)
    rix = {r: i for i, r in enumerate(route_list)}
    shards = defaultdict(list)
    for o in orgs:
        rec = [o["name"], tix[o["town"]], [rix[r] for r in o["routes"]], ", ".join(sorted(o["ratings"]))]
        keys = {w[:2] for w in norm(o["name"]).split() if w not in STOP and len(w) >= 2}
        for k in keys or {"__"}:
            shards[k].append(rec)
    sd = dist / "data" / "sponsors"
    sd.mkdir(parents=True, exist_ok=True)
    (sd / "meta.json").write_text(json.dumps({"towns": town_list, "routes": route_list}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for k, v in shards.items():
        (sd / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    box = SEARCH_BOX.format(base=BASE)
    js = SEARCH_JS.replace("__STOP__", json.dumps(sorted(STOP)))
    body = intro("Is this company a licensed UK visa sponsor?",
                 f"Search all {fmt(len(orgs))} organisations on the Home Office register of licensed sponsors. Register version {vtxt}.", crumbs)
    body += f"""<section><div class="wrap">{box}
<p class="note" style="margin:10px 0 0">Type any word from the company name. Companies are listed under their legal name, which can differ from the brand.</p>
{RESULTS}{NOTE}</div></section>{js}"""
    pages[f"{BASE}/search/"] = page(f"{BASE}/search/", "UK visa sponsor search: is this company a licensed sponsor? | VisaTide",
                                    f"Check whether a company is on the Home Office register of licensed sponsors. Search all {fmt(len(orgs))} organisations by name.", body, "uk")

    top_towns = " · ".join(f'<a href="{town_url[k]}">{e(towns[k])}</a> <span class="note">{fmt(n)}</span>' for n, k in big[:30])
    routes_links = "".join(f'<li><a href="{u}">{e(r)}</a> <span class="note">{fmt(len(by_route[r]))}</span></li>' for r, u in route_url.items())
    return {"orgs": len(orgs), "towns": len(big), "brated": len(brated), "top_towns": top_towns, "routes_links": routes_links,
            "search_box": box, "search_results": RESULTS, "search_js": js}
