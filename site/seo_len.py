"""Keep <title> and meta description inside what search engines show (Bing flags titles over ~70 characters)."""
import re

TITLE_MAX, DESC_MAX = 65, 158


def short_title(t):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= TITLE_MAX:
        return t
    base = t.rsplit(" | ", 1)[0] if " | " in t else t          # drop the brand suffix first
    if len(base) <= TITLE_MAX:
        return base
    for sep in (" (", ": ", " – ", " — ", ", ", " - "):         # then cut at the last natural break that fits
        i = base.rfind(sep, 0, TITLE_MAX + 1)
        if sep == ", ":                                           # a cut list says there is more
            i = base.rfind(sep, 0, TITLE_MAX + 1 - len(" and more"))
            if i >= 30:
                return base[:i].rstrip(" ,:–—-") + " and more"
            continue
        if i >= 30:
            return base[:i].rstrip(" ,:–—-")
    words = base[:TITLE_MAX].rsplit(" ", 1)[0].rstrip(" ,:–—-").split(" ")
    while words and words[-1].lower() in ("and", "or", "of", "the", "for", "in", "with", "&", "to", "a"):
        words.pop()
    return " ".join(words).rstrip(" ,:–—-|")


def short_desc(d):
    d = re.sub(r"\s+", " ", d).strip()
    if len(d) <= DESC_MAX:
        return d
    cut = d[:DESC_MAX]
    i = cut.rfind(". ")
    return cut[:i + 1] if i >= 90 else cut.rsplit(" ", 1)[0].rstrip(" ,;:–—-") + "…"
