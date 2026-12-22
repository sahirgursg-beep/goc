"""Language test score -> CLB/NCLC converter, from IRCC's language test equivalency charts.

Source: IRCC, "Language test equivalency charts" (operational manual), checked 2026-11-23.
For each level the minimum score is stored; a score reaches the highest level whose minimum it meets.
"""
import json

SOURCE = ("https://www.canada.ca/en/immigration-refugees-citizenship/corporate/publications-manuals/operational-bulletins-manuals/"
          "standard-requirements/language-requirements/test-equivalency-charts.html")
CHECKED = "2026-11-23"
SKILLS = ["reading", "writing", "listening", "speaking"]

# level -> (reading, writing, listening, speaking), as printed by IRCC
TESTS = {
    "ielts": {"name": "IELTS General Training", "lang": "English", "unit": "CLB", "step": "0.5", "max": [9, 9, 9, 9],
              "rows": {10: ("8.0", "7.5", "8.5", "7.5"), 9: ("7.0", "7.0", "8.0", "7.0"), 8: ("6.5", "6.5", "7.5", "6.5"), 7: ("6.0", "6.0", "6.0", "6.0"),
                       6: ("5.0", "5.5", "5.5", "5.5"), 5: ("4.0", "5.0", "5.0", "5.0"), 4: ("3.5", "4.0", "4.5", "4.0")},
              "note": "Only IELTS General Training counts for Express Entry. IELTS Academic results are not accepted."},
    "celpip": {"name": "CELPIP-General", "lang": "English", "unit": "CLB", "step": "1", "max": [12, 12, 12, 12],
               "rows": {10: ("10", "10", "10", "10"), 9: ("9", "9", "9", "9"), 8: ("8", "8", "8", "8"), 7: ("7", "7", "7", "7"),
                        6: ("6", "6", "6", "6"), 5: ("5", "5", "5", "5"), 4: ("4", "4", "4", "4")},
               "note": "CELPIP levels match CLB levels one to one. Scores of 11 and 12 count as CLB 10. Only CELPIP-General is accepted, not CELPIP-General LS."},
    "pte": {"name": "PTE Core", "lang": "English", "unit": "CLB", "step": "1", "max": [90, 90, 90, 90],
            "rows": {10: ("88-90", "90", "89-90", "89-90"), 9: ("78-87", "88-89", "82-88", "84-88"), 8: ("69-77", "79-87", "71-81", "76-83"),
                     7: ("60-68", "69-78", "60-70", "68-75"), 6: ("51-59", "60-68", "50-59", "59-67"), 5: ("42-50", "51-59", "39-49", "51-58"),
                     4: ("33-41", "41-50", "28-38", "42-50"), 3: ("24-32", "32-40", "18-27", "34-41")},
            "note": "Only PTE Core is accepted for Express Entry. PTE Academic results are not."},
    "tef": {"name": "TEF Canada", "lang": "French", "unit": "NCLC", "step": "1", "max": [300, 450, 360, 450],
            "rows": {10: ("263-300", "393-450", "316-360", "393-450"), 9: ("248-262", "371-392", "298-315", "371-392"), 8: ("233-247", "349-370", "280-297", "349-370"),
                     7: ("207-232", "310-348", "249-279", "310-348"), 6: ("181-206", "271-309", "217-248", "271-309"), 5: ("151-180", "226-270", "181-216", "226-270"),
                     4: ("121-150", "181-225", "145-180", "181-225")},
            "note": "For Express Entry, IRCC uses the previous score scale (“Équivalence ancien score”) whatever your test date. Enter the scores from that column of your results, not the scores out of 699."},
    "tcf": {"name": "TCF Canada", "lang": "French", "unit": "NCLC", "step": "1", "max": [699, 20, 699, 20],
            "rows": {10: ("549-699", "16-20", "549-699", "16-20"), 9: ("524-548", "14-15", "523-548", "14-15"), 8: ("499-523", "12-13", "503-522", "12-13"),
                     7: ("453-498", "10-11", "458-502", "10-11"), 6: ("406-452", "7-9", "398-457", "7-9"), 5: ("375-405", "6", "369-397", "6"),
                     4: ("342-374", "4-5", "331-368", "4-5")},
            "note": "Reading and listening are scored out of 699; writing and speaking out of 20."},
}
ORDER = ["ielts", "celpip", "pte", "tef", "tcf"]


def mins(t):
    """{level: [min reading, min writing, min listening, min speaking]} as floats."""
    return {lv: [float(c.split("-")[0]) for c in cells] for lv, cells in TESTS[t]["rows"].items()}


def table(t):
    d = TESTS[t]
    head = f'<tr><th>{d["unit"]} level</th>' + "".join(f'<th class="num">{s.capitalize()}</th>' for s in SKILLS) + "</tr>"
    body = "".join(f'<tr><td><b>{d["unit"]} {lv}</b></td>' + "".join(f'<td class="num">{c}</td>' for c in cells) + "</tr>"
                   for lv, cells in sorted(d["rows"].items(), reverse=True))
    return f'<div class="tablewrap"><table><thead>{head}</thead><tbody>{body}</tbody></table></div>'


def form(t):
    sel = "".join(f'<option value="{k}"{" selected" if k == t else ""}>{TESTS[k]["name"]}</option>' for k in ORDER)
    inputs = "".join(f'<label>{s.capitalize()}<input name="{s[0]}" inputmode="decimal" autocomplete="off"></label>' for s in SKILLS)
    return f"""<div class="card"><form id="clb" class="calcform" novalidate>
<label>Test<select name="test">{sel}</select></label>
<div class="four">{inputs}</div>
<p class="note" id="clbnote"></p>
</form>
<div id="clbout" aria-live="polite"></div></div>"""


def script():
    data = {k: {"unit": TESTS[k]["unit"], "max": TESTS[k]["max"], "note": TESTS[k]["note"], "m": mins(k)} for k in ORDER}
    return """<script>
(function(){var D=%s,f=document.getElementById('clb'),o=document.getElementById('clbout'),nt=document.getElementById('clbnote');
var S=['reading','writing','listening','speaking'];
function lvl(t,i,x){var m=D[t].m,best=null;Object.keys(m).forEach(function(k){if(x>=m[k][i]&&(best===null||+k>best))best=+k;});return best;}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1);}
function go(){var t=f.elements.test.value,d=D[t],low=t==='pte'?3:4;nt.textContent=d.note;var lv=[],shown=[],any=false;
S.forEach(function(s,i){var raw=f.elements[s[0]].value.trim().replace(',','.');var x=parseFloat(raw);
if(raw===''){lv.push(null);shown.push('–');return;}any=true;
if(!isFinite(x)||x<0||x>d.max[i]){lv.push(null);shown.push('Check score');return;}
var L=lvl(t,i,x);if(L===null){lv.push(low-1);shown.push('Below '+d.unit+' '+low);}else{lv.push(L);shown.push(d.unit+' '+L);}});
if(!any){o.innerHTML='';return;}
var cells=S.map(function(s,i){return '<div class="card"><div class="k">'+cap(s)+'</div><div class="v">'+shown[i]+'</div></div>';}).join('');
var sum='';if(lv.every(function(x){return x!==null;})){var lo=Math.min.apply(null,lv);
sum='<p><b>Lowest ability: '+(lo<low?'below '+d.unit+' '+low:d.unit+' '+lo)+'.</b> Program minimums apply to every ability, so the lowest one decides whether you qualify. '+
'The Federal Skilled Worker Program needs CLB 7 in all four.</p>';
var c=function(x){return Math.max(3,Math.min(10,x));};
var q='al='+c(lv[2])+'&ar='+c(lv[0])+'&aw='+c(lv[1])+'&as='+c(lv[3])+(d.unit==='NCLC'?'&l1lang=fr':'');
sum+='<p><a class="btn" href="/canada/express-entry/crs-calculator/?'+q+'">Use these levels in the CRS calculator</a></p>';}
o.innerHTML='<div class="grid" style="margin-top:14px">'+cells+'</div>'+sum;}
f.addEventListener('input',go);f.addEventListener('change',go);go();})();
</script>""" % json.dumps(data, separators=(",", ":"))


PROGRAM_URL = "https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/documents/language-requirements.html"
# (program, minimum level per ability in SKILLS order: reading, writing, listening, speaking)
PROGRAMS = [("Federal Skilled Worker", (7, 7, 7, 7)),
            ("Canadian Experience Class, job in TEER 0 or 1", (7, 7, 7, 7)),
            ("Canadian Experience Class, job in TEER 2 or 3", (5, 5, 5, 5)),
            ("Federal Skilled Trades", (4, 4, 5, 5))]


def fmt(v):
    return f"{v:g}"


def program_table(t):
    d, m = TESTS[t], mins(t)
    rows = ""
    for name, lv in PROGRAMS:
        cells = "".join(f'<td class="num">{fmt(m[l][i])}</td>' if l in m else '<td class="num">–</td>' for i, l in enumerate(lv))
        need = f"{d['unit']} {lv[0]}" if len(set(lv)) == 1 else f"{d['unit']} {lv[2]} listening and speaking, {d['unit']} {lv[0]} reading and writing"
        rows += f"<tr><td>{name}<br><span class=\"note\">{need}</span></td>{cells}</tr>"
    head = "<tr><th>Program</th>" + "".join(f'<th class="num">{s.capitalize()}</th>' for s in SKILLS) + "</tr>"
    targets = "".join(f"<li><b>{d['unit']} {lv}:</b> " + ", ".join(f"{s} {fmt(m[lv][i])}" for i, s in enumerate(SKILLS)) + "</li>" for lv in (5, 7, 9) if lv in m)
    return f"""<h2>Minimum {d['name']} scores for Express Entry</h2>
<p>Each program sets a minimum level for every ability. These are the lowest {d['name']} scores that reach it:</p>
<div class="tablewrap"><table><thead>{head}</thead><tbody>{rows}</tbody></table></div>
<h3>Scores for the levels people ask about most</h3>
<ul>{targets}</ul>
<p>These are eligibility minimums. Higher levels earn more CRS points: points for the first official language keep rising up to level 10 in each ability, and the skill-transferability points that depend on language reach their maximum at level 9 in all four abilities.</p>
<p class="note">Program minimums: IRCC, <a href="{PROGRAM_URL}" rel="noopener">Language test results for Express Entry</a>.</p>"""


def build(pages, page, intro, human):
    url0 = "/canada/express-entry/clb-converter/"
    crumbs = [("/", "VisaTide"), ("/canada/express-entry/draws/", "Express Entry"), (url0, "CLB converter")]
    others = lambda cur: " · ".join(f'<a href="{url0}{k}/">{TESTS[k]["name"]} to {TESTS[k]["unit"]}</a>' for k in ORDER if k != cur)
    src = (f'<p class="note">Source: IRCC, <a href="{SOURCE}" rel="noopener">Language test equivalency charts</a>, checked {human(CHECKED)}. '
           f'Your official level is the one IRCC calculates from the results in your Express Entry profile. Test results are valid for two years from the test date.</p>')
    tables = "".join(f'<h3 id="{k}">{TESTS[k]["name"]} to {TESTS[k]["unit"]}</h3><p class="note">{TESTS[k]["note"]}</p>{table(k)}' for k in ORDER)
    body = intro("Language test score to CLB converter",
                 "Turn IELTS, CELPIP, PTE Core, TEF Canada or TCF Canada scores into Canadian Language Benchmark levels, the way IRCC does for Express Entry.", crumbs[:2])
    body += f"""<section><div class="wrap">{form("ielts")}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How the conversion works</h2>
<p>IRCC does not average your scores. Each ability, reading, writing, listening and speaking, is converted on its own, and each one gets its own Canadian Language Benchmark (CLB) level, or NCLC for French. A score reaches a level when it meets that level's minimum in IRCC's chart.</p>
<p>CRS points are given per ability, so one weak skill costs points even when the rest are high. Program minimums apply to every ability too.</p>
</div>
<h2>Equivalency charts</h2>{tables}{src}</div></section>{script()}"""
    pages[url0] = page(url0, "IELTS, CELPIP, PTE, TEF, TCF to CLB converter (Express Entry) | VisaTide",
                       "Convert IELTS General, CELPIP, PTE Core, TEF Canada or TCF Canada scores to CLB/NCLC levels using IRCC's official equivalency charts.", body, "crs")
    for k in ORDER:
        d = TESTS[k]
        u = f"{url0}{k}/"
        body = intro(f"{d['name']} to {d['unit']} converter",
                     f"Enter your {d['name']} scores to see the {d['unit']} level for each ability, using IRCC's official chart for Express Entry.", crumbs)
        body += f"""<section><div class="wrap">{form(k)}</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>{d['name']} to {d['unit']} chart</h2><p class="sub">{d['note']}</p>{table(k)}{src}
<div class="prose">{program_table(k)}</div>
<p>Other tests: {others(k)}</p></div></section>{script()}"""
        pages[u] = page(u, f"{d['name']} to {d['unit']} converter and chart (Express Entry) | VisaTide",
                        f"Convert {d['name']} scores to {d['unit']} levels with IRCC's official equivalency chart, ability by ability.", body, "crs")
