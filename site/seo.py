"""Structured data (schema.org JSON-LD) for every page. Shared by VisaTide, LoadAndDuty and ContractorRules.

What it adds:
- BreadcrumbList on any page whose body has the <div class="crumbs"> trail made by intro().
- Organization (ZAL Enterprise Ltd) and WebSite on the home page.
- Article on /guides/<slug>/ pages and on the pages listed in ARTICLES, with the editor as author and the review date.
- Dataset on the pages listed in DATASETS (built in each site's build.py from its own data files).
"""
import html
import json
import re

ORG = {
    "@type": "Organization",
    "@id": "https://zalenterprise.co.uk/#org",
    "name": "ZAL Enterprise Ltd",
    "alternateName": "Zync AI Labs",
    "url": "https://zalenterprise.co.uk/",
    "address": {"@type": "PostalAddress", "streetAddress": "128 City Road", "addressLocality": "London",
                "postalCode": "EC1V 2NX", "addressCountry": "GB"},
    "identifier": {"@type": "PropertyValue", "propertyID": "Companies House company number", "value": "17616821"},
}
EDITOR = {"@type": "Person", "@id": "https://sahirgur.com/#person", "name": "Sahir Gür", "url": "https://sahirgur.com/"}
OGL_UK = "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"
OGL_CA = "https://open.canada.ca/en/open-government-licence-canada"
PD_US = "https://www.usa.gov/government-copyright"  # U.S. federal government works are in the public domain

LANG_HOMES = {"/es/": "es", "/zh/": "zh-Hans"}
CRUMBS = re.compile(r'<div class="crumbs">(.*?)</div>', re.S)
LINK = re.compile(r'<a href="([^"]+)">(.*?)</a>', re.S)
GUIDE = re.compile(r"^/guides/([^/]+)/$")


def _text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def graph(path, body, site, site_name, site_desc, guides=None, reviewed=None, datasets=None, articles=None):
    """Return the list of schema.org nodes for one page (empty list if none apply)."""
    nodes = []
    url = site + path
    site_ref = {"@id": site + "/#website"}
    if path == "/":
        nodes.append(ORG)
        nodes.append({"@type": "Organization", "@id": site + "/#brand", "name": site_name, "url": site + "/",
                      "logo": {"@type": "ImageObject", "url": site + "/assets/logo-512.png", "width": 512, "height": 512},
                      "image": site + "/assets/og.png", "parentOrganization": {"@id": ORG["@id"]}})
        nodes.append({"@type": "WebSite", "@id": site + "/#website", "name": site_name, "url": site + "/",
                      "description": site_desc, "inLanguage": "en", "image": site + "/assets/og.png",
                      "publisher": {"@id": site + "/#brand"}})
    elif path in LANG_HOMES:
        nodes.append({"@type": "CollectionPage", "url": url, "inLanguage": LANG_HOMES[path], "isPartOf": site_ref})
    m = CRUMBS.search(body)
    if m:
        items = [(u, _text(t)) for u, t in LINK.findall(m.group(1))]
        if len(items) >= 2:
            nodes.append({"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": t, "item": site + u} for i, (u, t) in enumerate(items)]})
    g = GUIDE.match(path)
    found = None
    if g and guides:
        found = next((x for x in guides if x.get("slug") == g.group(1)), None)
    if not found and articles:
        found = articles.get(path)
    if found:
        art = {"@type": "Article", "headline": found["title"][:110], "description": found.get("desc", ""),
               "mainEntityOfPage": url, "url": url, "inLanguage": "en", "isPartOf": site_ref,
               "image": site + "/assets/og.png",
               "author": EDITOR, "publisher": {"@id": ORG["@id"], "@type": "Organization", "name": ORG["name"]}}
        if found.get("reviewed") or reviewed:
            dm = str(found.get("reviewed") or reviewed)
            art["dateModified"] = dm + "T00:00:00+00:00" if len(dm) == 10 else dm
        src = [u for _, u in found.get("sources", [])]
        if src:
            art["citation"] = src
        nodes.append(art)
    d = (datasets or {}).get(path)
    if d:
        ds = {"@type": "Dataset", "name": d["name"], "description": d["description"], "url": url,
              "creator": {"@id": ORG["@id"], "@type": "Organization", "name": ORG["name"]},
              "isAccessibleForFree": True, "inLanguage": "en"}
        for k in ("keywords", "license", "version", "temporalCoverage", "spatialCoverage", "dateModified", "variableMeasured"):
            if d.get(k):
                ds[k] = d[k]
        if d.get("sources"):
            ds["isBasedOn"] = d["sources"]
        if d.get("download"):
            ds["distribution"] = [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": site + d["download"]}]
        nodes.append(ds)
    return nodes


def script(nodes):
    if not nodes:
        return ""
    data = json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>\n"
