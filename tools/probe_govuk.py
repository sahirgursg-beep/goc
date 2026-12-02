import json, re, sys, urllib.request
u = "https://www.gov.uk/api/content/guidance/immigration-rules/immigration-rules-appendix-skilled-occupations"
d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "visatide-bot"})))
print("TITLE", d.get("title"), d.get("public_updated_at"))
body = d["details"].get("body", "")
print("LEN", len(body))
for m in re.finditer(r"<h[23][^>]*>(.*?)</h[23]>", body): print("H", re.sub("<[^>]+>", "", m.group(1))[:120])
tables = re.findall(r"<table.*?</table>", body, re.S)
print("TABLES", len(tables))
for i, t in enumerate(tables):
    rows = re.findall(r"<tr.*?</tr>", t, re.S)
    print("T", i, "rows", len(rows))
    for r in rows[:3]:
        cells = [re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", c)).strip()[:80] for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
        print("  ", cells)
