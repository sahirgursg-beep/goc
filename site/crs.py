"""Express Entry CRS calculator page, using IRCC's grid as changed on November 3, 2026.

Source: IRCC, "Comprehensive Ranking System (CRS) criteria", canada.ca, page dated 2026-11-03.
The grid lives in GRID below so a future change is edited in one place.
"""
import json

GRID_DATE = "2026-11-03"
GRID_URL = "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/check-score/crs-criteria.html"

# Each table: [with spouse, without spouse]
GRID = {
    "age": {str(a): v for a, v in {
        17: [0, 0], 18: [90, 99], 19: [95, 105], 20: [100, 110], 21: [100, 110], 22: [100, 110], 23: [100, 110], 24: [100, 110],
        25: [100, 110], 26: [100, 110], 27: [100, 110], 28: [100, 110], 29: [100, 110], 30: [95, 105], 31: [90, 99], 32: [85, 94],
        33: [80, 88], 34: [75, 83], 35: [70, 77], 36: [65, 72], 37: [60, 66], 38: [55, 61], 39: [50, 55], 40: [45, 50],
        41: [35, 39], 42: [25, 28], 43: [15, 17], 44: [5, 6], 45: [0, 0]}.items()},
    # education keys: 0 less than secondary, 1 secondary, 2 one-year, 3 two-year, 4 bachelor or 3+ year, 5 two or more (one 3+ year), 6 master's/professional, 7 PhD
    "edu": [[0, 0], [28, 30], [84, 90], [91, 98], [112, 120], [119, 128], [126, 135], [140, 150]],
    # first official language, points per ability by CLB (index = CLB 0..10)
    "lang1": [[0, 0], [0, 0], [0, 0], [0, 0], [6, 6], [6, 6], [8, 9], [16, 17], [22, 23], [29, 31], [32, 34]],
    "lang2": [0, 0, 0, 0, 0, 1, 1, 3, 3, 6, 6],          # per ability; combined cap below
    "lang2_cap": [22, 24],
    "cwe_len": [[0, 0], [35, 40], [46, 53], [56, 64], [63, 72], [70, 80]],  # years 0..5+
    "cwe_high": {"none": 0, "1.3": 20, "1.5": 40, "2": 70},
    "offer": {"none": 0, "1.3": 50, "1.5": 70, "2": 100},
    "lmi_cap": [140, 150],
    "sp_edu": [0, 2, 6, 7, 8, 9, 10, 10],
    "sp_lang": [0, 0, 0, 0, 0, 1, 1, 3, 3, 5, 5],
    "sp_cwe": [0, 5, 7, 8, 9, 10],
}


def build(pages, page, intro, draws, human):
    latest = {}
    for d in draws:
        if d["category"] not in latest and d["crs_cutoff"]:
            latest[d["category"]] = d
    labels = {"general": "All programs", "cec": "Canadian Experience Class", "french": "French proficiency", "healthcare": "Healthcare",
              "trades": "Trades", "stem": "STEM", "transport": "Transport", "education": "Education", "agriculture": "Agriculture",
              "senior-managers": "Senior managers", "physicians": "Physicians", "pnp": "Provincial Nominee Program"}
    recent = sorted((d for c, d in latest.items() if c in labels and d["date"] >= "2025-01-01"), key=lambda d: d["date"], reverse=True)
    cmp = [{"label": labels[d["category"]], "crs": d["crs_cutoff"], "date": human(d["date"]), "id": d["id"], "url": f"/canada/express-entry/draws/{d['category']}/"} for d in recent]

    def opts(pairs):
        return "".join(f'<option value="{v}">{t}</option>' for v, t in pairs)
    clb = opts([("", "Choose")] + [(str(i), f"CLB {i}" + (" or more" if i == 10 else "") + (" or less" if i == 3 else "")) for i in range(10, 2, -1)])
    edu = opts([("0", "Less than secondary (high school)"), ("1", "Secondary diploma (high school)"), ("2", "One-year program"), ("3", "Two-year program"),
                ("4", "Bachelor's degree or a program of three years or more"), ("5", "Two or more credentials, one of them three years or more"),
                ("6", "Master's degree or professional degree (medicine, law, pharmacy…)"), ("7", "Doctoral degree (PhD)")])
    years = lambda top: opts([(str(i), "None or less than a year" if i == 0 else f"{i} year" + ("s" if i > 1 else "") + (" or more" if i == top else "")) for i in range(top + 1)])
    tiers = opts([("none", "No"), ("1.3", "Yes, at least 1.3 times the median wage"), ("1.5", "Yes, at least 1.5 times the median wage"), ("2", "Yes, at least twice the median wage")])

    def four(prefix):
        return "".join(f'<label>{a}<select name="{prefix}{k}">{clb}</select></label>' for k, a in (("l", "Listening"), ("r", "Reading"), ("w", "Writing"), ("s", "Speaking")))

    body = intro("Express Entry CRS calculator",
                 f'Work out your Comprehensive Ranking System score with the points grid IRCC introduced on {human(GRID_DATE)}, '
                 f'then compare it with the latest draw cut-offs. Nothing you enter leaves your browser.',
                 [("/", "VisaTide"), ("/canada/express-entry/draws/", "Express Entry draws")])
    body += f"""<section><div class="wrap calc">
<form id="crs" class="calcform" novalidate>
<fieldset><legend>You and your partner</legend>
<label>Do you have a spouse or common-law partner?<select name="partner">{opts([("no", "No"), ("yes", "Yes, and they will come with me to Canada"), ("stay", "Yes, but they won't come, or they are a Canadian citizen or permanent resident")])}</select></label>
<label>Your age<select name="age">{opts([(str(a), (f"{a} or younger" if a == 17 else f"{a} or older" if a == 45 else str(a))) for a in range(17, 46)])}</select></label>
<label>Your highest level of education<select name="edu">{edu}</select></label>
</fieldset>
<fieldset><legend>Language</legend>
<p class="note">Enter your Canadian Language Benchmark level for each ability. CELPIP scores equal CLB levels. For IELTS, PTE Core, TEF or TCF, convert your scores first with our <a href="/canada/express-entry/clb-converter/">CLB converter</a>, which uses IRCC's official charts.</p>
<label>Your first official language<select name="l1lang">{opts([("en", "English"), ("fr", "French")])}</select></label>
<div class="four">{four("a")}</div>
<label>Did you also take a test in the other official language?<select name="has2">{opts([("no", "No"), ("yes", "Yes")])}</select></label>
<div class="four" data-show="has2">{four("b")}</div>
</fieldset>
<fieldset><legend>Work experience and job offer</legend>
<label>Skilled work experience in Canada, last 10 years<select name="cwe">{years(5)}</select></label>
<label>Did at least 12 months of that experience come from a high-wage occupation?<select name="cweh">{tiers}</select></label>
<label>Do you have a valid job offer in a high-wage occupation?<select name="offer">{tiers}</select></label>
<label>Skilled work experience outside Canada, last 10 years<select name="fwe">{opts([("0", "None or less than a year"), ("1", "1 or 2 years"), ("3", "3 years or more")])}</select></label>
<label>Do you have a certificate of qualification in a trade from a Canadian province or territory?<select name="cert">{opts([("no", "No"), ("yes", "Yes")])}</select></label>
<p class="note">IRCC counts Canadian work experience or a high-wage job offer, whichever gives more points, but not both. High-wage occupations are defined by IRCC by their median wage.</p>
</fieldset>
<fieldset data-show="partner"><legend>Your spouse or partner</legend>
<label>Their highest level of education<select name="sedu">{edu}</select></label>
<label>Did they take an English or French test?<select name="shas">{opts([("no", "No"), ("yes", "Yes")])}</select></label>
<div class="four" data-show="shas">{four("c")}</div>
<label>Their skilled work experience in Canada<select name="scwe">{years(5)}</select></label>
</fieldset>
<fieldset><legend>Additional points</legend>
<label>Do you have a provincial or territorial nomination?<select name="pnp">{opts([("no", "No"), ("yes", "Yes")])}</select></label>
<label>Do you, or your accompanying partner, have a brother or sister in Canada who is a citizen or permanent resident and 18 or older?<select name="sib">{opts([("no", "No"), ("yes", "Yes")])}</select></label>
<label>Post-secondary education completed in Canada<select name="cedu">{opts([("0", "None"), ("1", "Credential of one or two years"), ("3", "Credential of three years or more")])}</select></label>
</fieldset>
</form>
<aside class="result" aria-live="polite">
<div class="card sticky">
<div class="k">Your CRS score</div>
<div class="v" id="total">–</div>
<p class="note" id="hint">Fill in your language levels to see your score.</p>
<table class="breakdown"><tbody>
<tr><td>Core / human capital</td><td class="num" id="pA">0</td></tr>
<tr><td>Spouse or partner</td><td class="num" id="pB">0</td></tr>
<tr><td>Skill transferability</td><td class="num" id="pC">0</td></tr>
<tr><td>Additional points</td><td class="num" id="pD">0</td></tr>
</tbody></table>
<h3 style="margin-top:18px">Latest draw cut-offs</h3>
<table class="breakdown" id="cmp"><tbody></tbody></table>
<p class="note">A draw invites profiles at or above its cut-off in the program or category it targets, and only if you are eligible for that program or category. Draws held before {human(GRID_DATE)} used the previous points grid, so their cut-offs are only a rough guide to scores under the new one.</p>
</div>
</aside>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>What changed on {human(GRID_DATE)}</h2>
<p>IRCC replaced the separate points for Canadian work experience and arranged employment with a Labour Market Integration factor worth up to 150 points (140 with a partner). It gives points either for Canadian work experience, counting its length and any high-wage experience, or for a job offer in a high-wage occupation, whichever is higher. Job offers no longer need a Labour Market Impact Assessment.</p>
<p>This calculator follows the grid on IRCC's CRS criteria page. It is an estimate for planning, not your official score: IRCC calculates that from your Express Entry profile. <a href="{GRID_URL}" rel="noopener">Read the official criteria</a>.</p>
</div></div></section>
<script>
(function(){{var G={json.dumps(GRID, separators=(",", ":"))},CMP={json.dumps(cmp, separators=(",", ":"))};
var f=document.getElementById('crs');function v(n){{return f.elements[n].value;}}
new URLSearchParams(location.search).forEach(function(val,key){{var el=f.elements[key];if(el&&[].some.call(el.options||[],function(o){{return o.value===val;}}))el.value=val;}});function n(x){{return x===''?null:parseInt(x,10);}}
function show(){{f.querySelectorAll('[data-show]').forEach(function(el){{var k=el.getAttribute('data-show');el.hidden=k==='partner'?v('partner')!=='yes':v(k)!=='yes';}});}}
function calc(){{show();var sp=v('partner')==='yes',i=sp?0:1;
var a=['l','r','w','s'].map(function(k){{return n(v('a'+k));}});var b=v('has2')==='yes'?['l','r','w','s'].map(function(k){{return n(v('b'+k));}}):null;
var t=document.getElementById('total'),h=document.getElementById('hint');
if(a.some(function(x){{return x===null;}})||(b&&b.some(function(x){{return x===null;}}))){{t.textContent='–';h.hidden=false;draw(null);return;}}h.hidden=true;
var edu=n(v('edu')),cwe=n(v('cwe')),fwe=n(v('fwe'));
var A=G.age[v('age')][i]+G.edu[edu][i];
A+=a.reduce(function(s,c){{return s+G.lang1[c][i];}},0);
if(b)A+=Math.min(G.lang2_cap[i],b.reduce(function(s,c){{return s+G.lang2[c];}},0));
var work=G.cwe_len[cwe][i]+G.cwe_high[v('cweh')],offer=G.offer[v('offer')];A+=Math.min(G.lmi_cap[i],Math.max(work,offer));
var B=0;if(sp){{B+=G.sp_edu[n(v('sedu'))];if(v('shas')==='yes'){{['l','r','w','s'].forEach(function(k){{var c=n(v('c'+k));if(c!==null)B+=G.sp_lang[c];}});}}B+=G.sp_cwe[n(v('scwe'))];B=Math.min(40,B);}}
var mn=Math.min.apply(null,a),lt=mn>=9?2:mn>=7?1:0,et=edu>=5?2:edu>=2?1:0,ct=cwe>=2?2:cwe===1?1:0,ft=fwe>=3?2:fwe>=1?1:0;
function pts(x,y){{if(!x||!y)return 0;return [[13,25],[25,50]][x-1][y-1];}}
var ce=Math.min(50,pts(et,lt)+pts(et,ct)),cf=Math.min(50,pts(ft,lt)+pts(ft,ct)),cq=0;
if(v('cert')==='yes')cq=mn>=7?50:mn>=5?25:0;var C=Math.min(100,ce+cf+cq);
var D=0;if(v('pnp')==='yes')D+=600;if(v('sib')==='yes')D+=15;D+=({{'0':0,'1':15,'3':30}})[v('cedu')];
var fr=v('l1lang')==='fr'?a:b,en=v('l1lang')==='fr'?b:a;
if(fr&&fr.every(function(c){{return c>=7;}}))D+=(en&&en.every(function(c){{return c>=5;}}))?50:25;D=Math.min(600,D);
var T=A+B+C+D;t.textContent=T;['A','B','C','D'].forEach(function(k,j){{document.getElementById('p'+k).textContent=[A,B,C,D][j];}});draw(T);}}
function draw(T){{document.querySelector('#cmp tbody').innerHTML=CMP.map(function(c){{var ok=T!==null&&T>=c.crs;
return '<tr><td><a href="'+c.url+'">'+c.label+'</a><div class="note">#'+c.id+', '+c.date+'</div></td><td class="num"><b>'+c.crs+'</b>'+(T===null?'':(ok?' <span class="up">✓</span>':' <span class="down">'+(T-c.crs)+'</span>'))+'</td></tr>';}}).join('');}}
f.addEventListener('change',calc);f.addEventListener('input',calc);calc();}})();
</script>"""
    url = "/canada/express-entry/crs-calculator/"
    pages[url] = page(url, "CRS calculator (November 2026 rules): Express Entry score | VisaTide",
                      f"Free Express Entry CRS calculator using IRCC's new points grid from {human(GRID_DATE)}, including the Labour Market Integration factor. Compare your score with the latest draw cut-offs.",
                      body, "crs")
