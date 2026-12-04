#!/usr/bin/env python3
"""Tell IndexNow (Bing and others) which pages changed in this build.

Usage: indexnow.py NEW_DIST PREV_DIST SITE_URL KEY
Compares each index.html in the new build with the previous one and submits only
new or changed, indexable pages. The key file {KEY}.txt must be in the site root.
"""
import hashlib, json, sys, urllib.request
from pathlib import Path

new, prev, site, key = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].rstrip("/"), sys.argv[4]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


urls = []
for f in sorted(new.rglob("index.html")):
    rel = f.relative_to(new)
    if rel.parts[0] == ".git":
        continue
    html = f.read_text(encoding="utf-8", errors="replace")
    if 'name="robots" content="noindex' in html:
        continue
    if digest(f) != digest(prev / rel):
        path = "/" + "/".join(rel.parts[:-1])
        urls.append(site + (path + "/" if path != "/" else "/"))
print(f"{len(urls)} changed pages")
if not urls:
    sys.exit(0)
host = site.split("://", 1)[1]
for i in range(0, len(urls), 10000):
    body = json.dumps({"host": host, "key": key, "keyLocation": f"{site}/{key}.txt", "urlList": urls[i:i + 10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=60) as r:
        print("IndexNow", r.status, len(urls[i:i + 10000]), "URLs")
