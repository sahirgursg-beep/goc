"""UK sponsor register pages: towns, routes, B-rated sponsors and a sharded name search.

Called from site/build.py with its page() and intro() helpers.
"""
import csv, gzip, html, json, re, unicodedata
from collections import Counter, defaultdict

e = html.escape
MIN_TOWN = 25        # organisations needed for a town page
SPLIT_TOWN = 2500    # above this, a town page is split by first letter
BASE = "/uk/sponsor-register"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "other"


def nice_town(variants):
    """Pick a readable spelling: the most common one that isn't all capitals, else title case."""
    good = [v for v, _ in variants.most_common() if v and not v.isupper()]
    if good:
        return good[0]
    v = variants.most_common(1)[0][0]
    return v.title() if v else "Not stated"


def rating(r):
    m = re.search(r"\((.*)\)", r)
    inner = (m.group(1) if m else r).replace("rating", "").strip()
    inner = re.sub(r"\s+", " ", inner).strip(" :")
    if inner.startswith("A"):
        return "A" if inner in ("A",) else inner
    if inner.startswith("B"):
        return "B"
    return inner or r


def first_key(name):
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"^(the)\s+", "", n)
    n = re.sub(r"[^a-z0-9]", "", n)
    return (n[:2] or "__").ljust(2, "_")


def letter(name):
    k = first_key(name)[0]
    return k if k.isalpha() else "0-9"


def load(data_dir):
    rows = list(csv.DictReader(gzip.open(data_dir / "uk-sponsors" / "latest.csv.gz", "rt", encoding="utf-8")))
    orgs = {}
    town_names = defaultdict(Counter)
    for r in rows:
        clean = re.sub(r"\s+", " ", r["town"]).strip(" ,.;:-")
        tkey = slug(clean)  # "London", "LONDON" and "London," are one town
        town_names[tkey][clean] += 1
        key = (r["name"].casefold(), tkey)
        o = orgs.setdefault(key, {"name": r["name"], "tkey": tkey, "county": r["county"], "routes": [], "ratings": set()})
        o["routes"].append(r["route"])
        o["ratings"].add(rating(r["rating"]))
    towns = {k: nice_town(v) for k, v in town_names.items()}
    for o in orgs.values():
        o["town"] = towns[o["tkey"]]
        o["routes"] = sorted(set(o["routes"]))
    return list(orgs.values()), towns


def org_table(orgs, show_town=False):
    head = "<th>Organisation</th>" + ("<th>Town</th>" if show_town else "") + "<th>Routes</th><th>Rating</th>"
    trs = "".join(
        f'<tr><td>{e(o["name"])}</td>' + (f'<td>{e(o["town"])}</td>' if show_town else "") +
        f'<td class="note">{e("; ".join(o["routes"]))}</td><td>{e(", ".join(sorted(o["ratings"])))}</td></tr>'
        for o in sorted(orgs, key=lambda o: o["name"].casefold()))
    return (f'<div class="filters" style="margin-bottom:12px"><label class="note" style="display:grid;gap:4px">Filter this list'
            f'<input id="q" type="search" placeholder="Type part of a name" style="font:inherit;padding:8px 12px;border:1px solid var(--line);border-radius:8px;min-width:260px"></label>'
            f'<span class="note" id="qc"></span></div>'
            f'<div class="tablewrap"><table id="t"><thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table></div>')


FILTER_JS = """<script>
(function(){var q=document.getElementById('q');if(!q)return;var r=[].slice.call(document.querySelectorAll('#t tbody tr')),c=document.getElementById('qc');
function go(){var v=q.value.trim().toLowerCase(),k=0;r.forEach(function(t){var ok=!v||t.cells[0].textContent.toLowerCase().indexOf(v)>-1;t.hidden=!ok;if(ok)k++;});c.textContent=k.toLocaleString()+' shown';}
q.addEventListener('input',go);go();})();
</script>"""

NOTE = ('<p class="note">Being on the register means the Home Office has licensed the organisation to sponsor workers on the routes shown. '
        'It does not mean the organisation is hiring or will sponsor you. Source: Home Office, Register of licensed sponsors: workers, '
        'published on GOV.UK under the Open Government Licence v3.0.</p>')


def build(pages, page, intro, fmt, human, data_dir, dist, version):
    orgs, towns = load(data_dir)
    vtxt = human(version)
    by_town = defaultdict(list)
    for o in orgs:
        by_town[o["tkey"]].append(o)
    big = sorted(((len(v), k) for k, v in by_town.items() if len(v) >= MIN_TOWN and k and k != "other"), reverse=True)
    town_url = {}
    for n, k in big:
        town_url[k] = f"{BASE}/town/{k}/"
    crumbs = [("/", "VisaTide"), (BASE + "/", "UK sponsor register")]

    # ---- town pages
    for n, k in big:
        name, lst, url = towns[k], by_town[k], town_url[k]
        sw = sum(1 for o in lst if "Skilled Worker" in o["routes"])
        b = sum(1 for o in lst if "B" in o["ratings"])
        cards = (f'<section><div class="wrap grid"><div class="card"><div class="k">Licensed organisations</div><div class="v">{fmt(n)}</div><div class="n">in {e(name)}</div></div>'
                 f'<div class="card"><div class="k">Licensed for Skilled Worker</div><div class="v">{fmt(sw)}</div><div class="n">{sw / n * 100:.0f}% of them</div></div>'
                 f'<div class="card"><div class="k">B-rated</div><div class="v">{fmt(b)}</div><div class="n">cannot assign new certificates until compliant</div></div></div></section>')
        title = f"Visa sponsors in {name}: {fmt(n)} licensed organisations"
        lede = f"Every organisation in {e(name)} on the Home Office register of licensed sponsors, version {vtxt}."
        if n > SPLIT_TOWN:
            groups = defaultdict(list)
            for o in lst:
                groups[letter(o["name"])].append(o)
            keys = sorted(groups, key=lambda x: (x == "0-9", x))
            idx = "".join(f'<a class="card" href="{url}{g}/" style="text-decoration:none;color:inherit;padding:14px 18px"><b>{g.upper()}</b> <span class="note">{fmt(len(groups[g]))}</span></a>' for g in keys)
            body = intro(title, lede, crumbs) + cards + f"""<section style="padding-top:0"><div class="wrap">
<h2>Browse by first letter</h2><p class="sub">{e(name)} has too many sponsors for one page. Pick a letter, or <a href="{BASE}/search/">search by name</a>.</p>
<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(110px,1fr))">{idx}</div>{NOTE}</div></section>"""
            pages[url] = page(url, f"{title} | VisaTide", f"All {fmt(n)} Home Office licensed visa sponsors in {name}, by first letter. Updated {vtxt}.", body, "uk")
            for g in keys:
                gu = f"{url}{g}/"
                body = intro(f"Visa sponsors in {name}: {g.upper()}", f"{fmt(len(groups[g]))} licensed organisations in {e(name)} starting with {g.upper()}. Register version {vtxt}.",
                             crumbs + [(url, name)])
                body += f'<section><div class="wrap">{org_table(groups[g])}{NOTE}</div></section>{FILTER_JS}'
                pages[gu] = page(gu, f"Visa sponsors in {name} starting with {g.upper()} | VisaTide",
                                 f"{fmt(len(groups[g]))} Home Office licensed sponsors in {name} starting with {g.upper()}.", body, "uk")
        else:
            body = intro(title, lede, crumbs) + cards + f'<section style="padding-top:0"><div class="wrap"><h2>All licensed sponsors in {e(name)}</h2>{org_table(lst)}{NOTE}</div></section>{FILTER_JS}'
            pages[url] = page(url, f"{title} | VisaTide", f"All {fmt(n)} Home Office licensed visa sponsors in {name}, with routes and ratings. Updated {vtxt}.", body, "uk")

    # ---- towns index
    trs = "".join(f'<tr><td><a href="{town_url[k]}">{e(towns[k])}</a></td><td class="num">{fmt(n)}</td></tr>' for n, k in big)
    body = intro("UK visa sponsors by town", f"Towns and cities with at least {MIN_TOWN} licensed sponsors on the Home Office register, version {vtxt}.", crumbs)
    body += f'<section><div class="wrap"><div class="tablewrap"><table><thead><tr><th>Town</th><th class="num">Licensed organisations</th></tr></thead><tbody>{trs}</tbody></table></div>{NOTE}</div></section>'
    pages[f"{BASE}/towns/"] = page(f"{BASE}/towns/", "UK visa sponsors by town and city | VisaTide",
                                   f"Licensed visa sponsors in {len(big)} UK towns and cities, from the Home Office register.", body, "uk")

    # ---- routes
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
        top = "".join(f'<tr><td>{f"<a href={chr(34)}{town_url[k]}{chr(34)}>{e(towns[k])}</a>" if k in town_url else e(towns[k] or "Not stated")}</td><td class="num">{fmt(n)}</td></tr>' for k, n in tc.most_common(20))
        listing = (f'<h2>All {fmt(len(lst))} sponsors</h2>{org_table(lst, show_town=True)}' if len(lst) <= 3000 else
                   f'<p class="sub">This route has too many sponsors to list on one page. Browse <a href="{BASE}/towns/">by town</a> or <a href="{BASE}/search/">search by name</a>.</p>')
        body = intro(f"{r} sponsors in the UK", f"{fmt(len(lst))} organisations licensed to sponsor workers on the {e(r)} route. Register version {vtxt}.", crumbs)
        body += f"""<section><div class="wrap">
<h2>Where they are</h2><div class="tablewrap" style="max-width:560px"><table><thead><tr><th>Town</th><th class="num">Sponsors</th></tr></thead><tbody>{top}</tbody></table></div>
<div style="height:32px"></div>{listing}{NOTE}</div></section>{FILTER_JS}"""
        pages[url] = page(url, f"{r} visa sponsors: {fmt(len(lst))} licensed organisations | VisaTide",
                          f"All {fmt(len(lst))} Home Office licensed sponsors for the {r} route, by town. Updated {vtxt}.", body, "uk")

    # ---- B-rated
    brated = [o for o in orgs if "B" in o["ratings"]]
    body = intro("B-rated UK visa sponsors", f"{fmt(len(brated))} organisations on the register currently hold a B rating. Register version {vtxt}.", crumbs)
    body += f"""<section><div class="wrap prose"><p>The Home Office downgrades a sponsor to a B rating when it finds compliance problems. A B-rated sponsor must follow an action plan and cannot assign new certificates of sponsorship until it is back to an A rating. If the action plan is not completed, the licence can be revoked.</p></div></section>
<section style="padding-top:0"><div class="wrap">{org_table(brated, show_town=True)}{NOTE}</div></section>{FILTER_JS}"""
    pages[f"{BASE}/b-rated/"] = page(f"{BASE}/b-rated/", f"B-rated UK visa sponsors ({fmt(len(brated))}) | VisaTide",
                                     f"All {fmt(len(brated))} B-rated organisations on the Home Office sponsor register, with town and route. Updated {vtxt}.", body, "uk")

    # ---- search shards
    shards = defaultdict(list)
    for o in orgs:
        shards[first_key(o["name"])].append([o["name"], o["town"], o["routes"], ", ".join(sorted(o["ratings"]))])
    sd = dist / "data" / "sponsors"
    sd.mkdir(parents=True, exist_ok=True)
    for k, v in shards.items():
        v.sort(key=lambda x: x[0].casefold())
        (sd / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    body = intro("Is this company a licensed UK visa sponsor?",
                 f"Search all {fmt(len(orgs))} organisations on the Home Office register of licensed sponsors by name. Register version {vtxt}.", crumbs)
    body += f"""<section><div class="wrap">
<div class="card" style="max-width:720px">
<label for="s" style="display:grid;gap:8px;font-weight:600">Organisation name
<input id="s" type="search" autocomplete="off" placeholder="Start typing, for example: Tesco" style="font:inherit;padding:12px 14px;border:1px solid var(--line);border-radius:8px"></label>
<p class="note" style="margin:10px 0 0">Matches the start of the registered name (a leading “The” is ignored). Companies are listed under their legal name, which can differ from the brand.</p>
</div>
<p id="sc" class="note" role="status" style="margin-top:18px"></p>
<div class="tablewrap" id="sw" hidden><table><thead><tr><th>Organisation</th><th>Town</th><th>Routes</th><th>Rating</th></tr></thead><tbody id="sr"></tbody></table></div>
{NOTE}</div></section>
<script>
(function(){{var i=document.getElementById('s'),c=document.getElementById('sc'),w=document.getElementById('sw'),b=document.getElementById('sr'),cache={{}};
function key(s){{s=s.normalize('NFKD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().replace(/^the\\s+/,'').replace(/[^a-z0-9]/g,'');return s;}}
function esc(s){{return s.replace(/[&<>"]/g,function(m){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[m];}});}}
function show(rows,q){{var m=rows.filter(function(r){{return key(r[0]).indexOf(q)===0;}});w.hidden=!m.length;
c.textContent=m.length?(m.length>300?'Showing the first 300 of '+m.length.toLocaleString()+' matches. Type more to narrow it down.':m.length+' match'+(m.length>1?'es':'')+'.'):'No licensed sponsor starts with that name. Check the spelling or try the company’s legal name.';
b.innerHTML=m.slice(0,300).map(function(r){{return '<tr><td>'+esc(r[0])+'</td><td>'+esc(r[1])+'</td><td class="note">'+esc(r[2].join('; '))+'</td><td>'+esc(r[3])+'</td></tr>';}}).join('');}}
var t;i.addEventListener('input',function(){{clearTimeout(t);t=setTimeout(function(){{var q=key(i.value);if(q.length<2){{w.hidden=true;c.textContent=q.length?'Type at least two letters.':'';return;}}
var k=q.slice(0,2);if(cache[k]){{show(cache[k],q);return;}}c.textContent='Searching…';
fetch('/data/sponsors/'+k+'.json').then(function(r){{return r.ok?r.json():[];}}).then(function(d){{cache[k]=d;show(d,key(i.value));}}).catch(function(){{c.textContent='Search could not load. Check your connection and try again.';}});}},150);}});
var p=new URLSearchParams(location.search).get('q');if(p){{i.value=p;i.dispatchEvent(new Event('input'));}}}})();
</script>"""
    pages[f"{BASE}/search/"] = page(f"{BASE}/search/", "UK visa sponsor search: is this company a licensed sponsor? | VisaTide",
                                    f"Check whether a company is on the Home Office register of licensed sponsors. Search all {fmt(len(orgs))} organisations by name.", body, "uk")

    top_towns = "".join(f'<a href="{town_url[k]}">{e(towns[k])}</a> <span class="note">{fmt(n)}</span> · ' for n, k in big[:30]).rstrip(" · ")
    routes_links = "".join(f'<li><a href="{u}">{e(r)}</a> <span class="note">{fmt(len(by_route[r]))}</span></li>' for r, u in route_url.items())
    return {"orgs": len(orgs), "towns": len(big), "brated": len(brated), "top_towns": top_towns, "routes_links": routes_links}
