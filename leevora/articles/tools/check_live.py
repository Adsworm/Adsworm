#!/usr/bin/env python3
"""Checks on pages built by build_live.py / edit_live.py, before they go to the server.

Usage: python3 check_live.py <site output folder> <folder with saved live pages>
"""
import base64, collections, glob, hashlib, json, os, re, sys
from bs4 import BeautifulSoup

SITE = "https://leevoraaesthetics.com"


def hashes(raw):
    csp = re.search(r'http-equiv="content-security-policy"[^>]*content="([^"]*)"|content="([^"]*)"[^>]*http-equiv="content-security-policy"', raw)
    csp = (csp.group(1) or csp.group(2)) if csp else ""
    bad = []
    for m in re.finditer(r"(?s)<(script|style)([^>]*)>(.*?)</\1>", raw):
        if "ld+json" in m.group(2) or "src=" in m.group(2):
            continue
        if "sha256-" + base64.b64encode(hashlib.sha256(m.group(3).encode()).digest()).decode() not in csp:
            bad.append("%s of %d characters is not in the security policy" % (m.group(1), len(m.group(3))))
    return bad if csp else ["no security policy"]


def main(out, pages):
    built = {"/" + os.path.relpath(os.path.dirname(f), out).replace("\\", "/").strip(".") + "/": f for f in glob.glob(os.path.join(out, "**", "index.html"), recursive=True)}
    built = {re.sub("/+", "/", k): v for k, v in built.items()}
    live = {"/" if f == "home.html" else "/" + f[:-5].replace("__", "/") + "/" for f in os.listdir(pages) if f.endswith(".html")}
    live.add("/opening-welcome/")  # on the server, left out of the sitemap on purpose
    assets = set()
    for f in glob.glob(os.path.join(pages, "*.html")):
        assets.update(re.findall(r"/(?:_astro|og|brand|audio)/[^\s\"',)?]+", open(f, encoding="utf-8").read()))
    total = 0
    for path, f in sorted(built.items()):
        raw = open(f, encoding="utf-8").read()
        s = BeautifulSoup(raw, "html.parser")
        err = hashes(raw)
        new = path not in live
        head = lambda **k: (s.find("meta", **k) or {}).get("content", "")
        title, desc = s.title.string, head(attrs={"name": "description"})
        if s.find("link", rel="canonical")["href"] != SITE + path: err.append("canonical is " + s.find("link", rel="canonical")["href"])
        if "noindex" in head(attrs={"name": "robots"}): err.append("noindex")
        if new and not 30 <= len(title) <= 62: err.append("title has %d characters" % len(title))
        if new and not 110 <= len(desc) <= 162: err.append("description has %d characters" % len(desc))
        if head(property="og:url") != SITE + path: err.append("og:url")
        if len(s.find_all("h1")) != 1: err.append("%d h1" % len(s.find_all("h1")))
        if new:
            err += ["inline style: " + str(x)[:80] for x in s.select("main [style]")][:3]
        ids = collections.Counter(x["id"] for x in s.find_all(id=True))
        err += ["id twice: " + k for k, n in ids.items() if n > 1]
        for x in s.find_all(True):
            for a in ("aria-labelledby", "aria-describedby", "for"):
                for t in (x.get(a) or "").split():
                    if t not in ids: err.append("%s points to missing #%s" % (a, t))
        for a in s.find_all("a", href=True):
            h = a["href"].split("?")[0]
            if h.startswith("#") and len(h) > 1 and h[1:] not in ids: err.append("missing anchor " + h)
            if h.startswith("/"):
                p = h.split("#")[0]
                if p not in live and p not in built and not re.search(r"\.\w+$", p): err.append("link to a page that does not exist: " + h)
        for u in set(re.findall(r"(?<=[\"' ,(])/(?:media|_astro|og)/[^\s\"',)?]+", raw)):
            if u.startswith("/media/"):
                if not os.path.exists(out + u): err.append("missing picture " + u)
            elif u not in assets: err.append("unknown asset " + u)
        for x in s.find_all("img"):
            if x.get("alt") is None: err.append("img without alt")
        ld = s.find("script", type="application/ld+json")
        g = json.loads(ld.string)["@graph"]
        faq = [n for n in g if n["@type"] == "FAQPage"]
        shown = [x.get_text(strip=True) for x in s.select("main .faq__q-text")]
        if new and [q["name"] for q in faq[0]["mainEntity"]] != shown and [q["name"].replace("'", "’") for q in faq[0]["mainEntity"]] != shown: err.append("FAQ schema and page differ")
        if new:
            for x in s.select("main script, main .article-body__sources"): x.extract()
            left = re.findall(r"(?i)chemical-peel(?!s/)|does-laser-hair-reduction-hurt(?!/)|preview|undefined|lorem", s.find("main").decode().replace("/journal/does-laser-hair-reduction-hurt/", "") + s.title.string + desc + ld.string)
            err += ["left over from the template: " + x for x in set(left)]
            txt = re.sub(r"\s+", " ", s.find("main").get_text(" "))
            err += ["character %r in the text: …%s…" % (c, txt[max(0, txt.find(c) - 40):txt.find(c) + 30]) for c in "—!" if c in txt]
        words = len(re.findall(r"\w+", " ".join(x.get_text(" ") for x in s.select(".article-body, .in-short, .faqb, #overview, #what-happens, #service-notes"))))
        print("%s %-58s %s title %d, description %d%s" % ("FAIL" if err else "ok  ", path, "new " if new else "edit", len(title), len(desc), ", %d words" % words if new else ""))
        for e in list(dict.fromkeys(err))[:12]: print("       -", e)
        total += bool(err)
    print("%d pages, %d with problems" % (len(built), total))
    return total


if __name__ == "__main__":
    sys.exit(1 if main(*sys.argv[1:3]) else 0)
