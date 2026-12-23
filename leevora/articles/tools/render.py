#!/usr/bin/env python3
"""Render Leevora journal drafts into the live journal's own markup.

Reads the article sources in ../*.md (YAML frontmatter + Markdown with
`:::component` blocks) and writes ../preview/<slug>.html. The page shell,
the CSS and every component are cloned from three saved copies of live
journal pages in ./donors, so a preview looks the way the published page
would. Nothing here publishes anything: previews are marked noindex.

Usage: python3 render.py [file.md ...]   (no arguments = every article)
"""
import copy, glob, html, json, os, re, subprocess, sys, urllib.parse
import yaml
from bs4 import BeautifulSoup, Comment

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://leevoraaesthetics.com"
WA = "https://wa.me/918076467352?text="
TONES = ["sky", "butter", "blush", "mint", "lilac"]
PLACEMENT_CODE = {"article": "A", "article-ask": "Q", "article-rail": "R"}


def load(name):
    return open(os.path.join(HERE, "donors", name + ".html"), encoding="utf-8", errors="ignore").read()


def soup_of(name):
    return BeautifulSoup(load(name), "html.parser")


def slugify(t):
    t = re.sub(r"[’'`]", "", t.lower())
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def smart(t):
    """Typographic quotes, as the live journal uses."""
    t = re.sub(r"(?<=\w)'(?=\w)", "’", t)
    t = re.sub(r'"([^"]+)"', r"“\1”", t)
    t = re.sub(r"(^|[\s(])'([^']+)'", r"\1‘\2’", t)
    return t.replace("'", "’")


def inline(md):
    """Inline Markdown to HTML: links, bold, italics. Text is escaped first; URLs are left untouched."""
    parts = re.split(r"(\[[^\]]+\]\([^)\s]+\))", md)
    out = ""
    for part in parts:
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)\s]+)\)", part)
        if m:
            out += '<a href="%s">%s</a>' % (html.escape(m.group(2)), fmt(m.group(1)))
        else:
            out += fmt(part)
    return out


def fmt(text):
    out = html.escape(smart(text), quote=False)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<em>\1</em>", out)


def frag(markup):
    return BeautifulSoup(markup, "html.parser")


def set_html(tag, markup):
    tag.clear()
    tag.append(frag(markup))


# ---------------------------------------------------------------- parsing

def parse(path):
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    if not m:
        raise SystemExit(path + ": no frontmatter")
    fm = yaml.safe_load(m.group(1))
    body = m.group(2)
    art = {"fm": fm, "opening": [], "sections": [], "faq": [], "sources": [], "path": path}
    lines = body.split("\n")
    i, cur = 0, art["opening"]
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("## "):
            sec = {"h": ln[3:].strip(), "blocks": []}
            art["sections"].append(sec)
            cur = sec["blocks"]
            i += 1
        elif ln.startswith(":::") and ln.strip() != ":::":
            head = ln[3:].strip()
            kind, _, arg = head.partition(" ")
            inner = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                inner.append(lines[i])
                i += 1
            i += 1
            if kind == "faq":
                q = None
                for x in inner:
                    if x.startswith("### "):
                        q = {"q": x[4:].strip(), "a": []}
                        art["faq"].append(q)
                    elif x.strip() and q is not None:
                        q["a"].append(x.strip())
            elif kind == "sources":
                art["sources"] = [x[2:].strip() for x in inner if x.startswith("- ")]
            else:
                cur.append({"kind": kind, "arg": arg.strip(), "lines": [x for x in inner if x.strip()]})
        elif ln.startswith("<!--"):
            cur.append({"kind": "comment", "text": ln.strip()})
            i += 1
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].strip())
                i += 1
            cur.append({"kind": "ul", "items": items})
        elif ln.strip():
            para = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("## ", ":::", "- ", "<!--")):
                para.append(lines[i].strip())
                i += 1
            cur.append({"kind": "p", "text": " ".join(para)})
        else:
            i += 1
    return art


def pairs(lines):
    out = []
    for x in lines:
        x = re.sub(r"^[-+*]\s+", "", x.strip())
        a, _, b = x.partition(" :: ")
        out.append((a.strip(), b.strip()))
    return out


# -------------------------------------------------------------- components

class Kit:
    """Component prototypes cloned from live pages."""

    def __init__(self):
        self.T = soup_of("does-laser-hair-reduction-hurt")
        F = soup_of("fat-freezing-is-it-safe")
        B = soup_of("balayage-global-colour-or-streaks")
        pick = lambda s, sel: copy.copy(s.select_one(sel))
        self.pick = pick(F, "fieldset.jr-pick")
        self.glance = pick(F, "div.jr-glance")
        self.myths = pick(F, "ul.jr-myths")
        self.fit = pick(F, "div.jr-fit")
        self.note_plain = [copy.copy(n) for n in F.select("aside.jr-note") if not n.select_one(".jr-note__glyph")][0]
        self.note_glyph = [copy.copy(n) for n in F.select("aside.jr-note") if n.select_one(".jr-note__glyph")][0]
        self.steps = pick(self.T, "ol.jr-steps")
        self.compare = pick(self.T, "div.jr-compare")
        self.cta = pick(self.T, "aside.jr-cta")
        self.ask = pick(self.T, "div.jr-ask")
        self.sources = pick(self.T, "section.article-body__sources")
        self.faq = pick(B, "section.faqb")
        self.assets = json.load(open(os.path.join(HERE, "assets.json"), encoding="utf-8"))

    @staticmethod
    def assets_static():
        return json.load(open(os.path.join(HERE, "assets.json"), encoding="utf-8"))

    def p(self, text):
        return frag('<p class="bl-p">%s</p>' % inline(text))

    def ul(self, items):
        lis = "".join('<li class="bl-ul__item">%s</li>' % inline(x) for x in items)
        return frag('<ul class="bl-ul" role="list">%s</ul>' % lis)

    def make_pick(self, legend, rows, n=0):
        el = copy.copy(self.pick)
        el.select_one(".jr-pick__title").string = smart(legend)
        body = el.select_one(".jr-pick__body")
        for x in body.select("input"):
            x.decompose()
        chips, panels = el.select_one(".jr-pick__chips"), el.select_one(".jr-pick__panels")
        chips.clear(); panels.clear()
        ins = ""
        for i, (chip, panel) in enumerate(rows):
            ins += '<input class="jr-pick__input" type="radio" name="opening-%d" id="opening-%d-%d"%s>' % (n, n, i, " checked" if i == 0 else "")
            chips.append(frag('<label class="jr-pick__chip" for="opening-%d-%d">%s</label>' % (n, i, html.escape(smart(chip)))))
            panels.append(frag('<p class="jr-pick__panel">%s</p>' % inline(panel)))
        body.insert(0, frag(ins))
        return el

    def make_glance(self, rows):
        el = copy.copy(self.glance)
        grid = el.select_one(".jr-glance__grid")
        grid.clear()
        for i, (label, text) in enumerate(rows):
            grid.append(frag('<li class="jr-tile" data-tone="%s"> <span class="jr-tile__label">%s</span> <span class="jr-tile__text">%s</span> </li>'
                             % (TONES[i % 4], html.escape(smart(label)), inline(text))))
        return el

    def make_myths(self, rows):
        el = copy.copy(self.myths)
        proto = copy.copy(el.find("li"))
        el.clear()
        for myth, fact in rows:
            li = copy.copy(proto)
            li.select_one(".jr-myth__text").string = smart(myth)
            set_html(li.select_one(".jr-myth__fact p"), inline(fact))
            el.append(li)
        return el

    def make_steps(self, rows):
        el = copy.copy(self.steps)
        proto = copy.copy(el.find("li"))
        el.clear()
        for i, (title, text) in enumerate(rows):
            li = copy.copy(proto)
            li["data-tone"] = TONES[i % 5]
            li.select_one(".jr-step__num").string = "%02d" % (i + 1)
            li.select_one(".jr-step__title").string = smart(title)
            set_html(li.select_one(".jr-step__body > p:not(.jr-step__title)"), inline(text))
            el.append(li)
        return el

    def make_compare(self, lines):
        rows = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lines if not re.match(r"^\s*\|?[\s:|-]+\|?\s*$", x)]
        head, rest = rows[0], rows[1:]
        el = copy.copy(self.compare)
        corner = '<th scope="col">%s</th>' % inline(head[0]) if head[0] else "<td></td>"
        thead = "<tr>%s%s</tr>" % (corner, "".join('<th scope="col">%s</th>' % inline(h) for h in head[1:]))
        tbody = ""
        for r in rest:
            tbody += '<tr> <th scope="row">%s</th>%s </tr>' % (
                inline(r[0]), "".join('<td data-label="%s">%s</td>' % (html.escape(head[k + 1]), inline(c)) for k, c in enumerate(r[1:])))
        set_html(el.find("table"), "<thead> %s </thead> <tbody> %s </tbody>" % (thead, tbody))
        return el

    def make_fit(self, arg, lines):
        el = copy.copy(self.fit)
        titles = [t.strip() for t in arg.split("|")] if arg else ["It tends to suit", "It may not suit"]
        boxes = el.select(".jr-fit__box")
        groups = [[x[1:].strip() for x in lines if x.strip().startswith("+")], [x[1:].strip() for x in lines if x.strip().startswith("-")]]
        for box, title, items in zip(boxes, titles, groups):
            box.select_one(".jr-fit__title").string = smart(title)
            lst = box.select_one(".jr-fit__list")
            proto = copy.copy(lst.find("li"))
            lst.clear()
            for it in items:
                li = copy.copy(proto)
                set_html(li.find("span"), inline(it))
                lst.append(li)
        return el

    def make_note(self, arg, lines):
        tone, _, title = arg.partition(" ")
        glyph = title.startswith("!")
        title = title.lstrip("! ").strip()
        el = copy.copy(self.note_glyph if glyph else self.note_plain)
        el["data-tone"] = tone
        t = el.select_one(".jr-note__title")
        g = t.select_one(".jr-note__glyph")
        t.clear()
        if g is not None:
            t.append(g)
        t.append(" " + title + " ")
        for p in el.find_all("p"):
            if "jr-note__title" not in (p.get("class") or []):
                p.decompose()
        for x in lines:
            el.append(frag("<p>%s</p>" % inline(x)))
        return el

    def make_cta(self, text):
        el = copy.copy(self.cta)
        el.select_one(".jr-cta__text").string = smart(text)
        return el

    def make_ask(self, sec_id, arg, lines):
        el = copy.copy(self.ask)
        if arg:
            el.select_one(".jr-ask__hint").string = arg
        lst = el.select_one(".jr-ask__list")
        proto = copy.copy(lst.find("li"))
        lst.clear()
        for i, q in enumerate(x.lstrip("-[ ]").strip() for x in lines):
            li = copy.copy(proto)
            fid = "%s-1-%d" % (sec_id, i)
            li.find("label")["for"] = fid
            li.find("input")["id"] = fid
            li.find("label").find_all("span")[-1].string = smart(q)
            lst.append(li)
        return el


# ------------------------------------------------------------------ page

def cid_of(tag):
    return [k for k in tag.attrs if k.startswith("data-astro-cid-")]


def scope(s, kit):
    """Astro scopes its CSS with data-astro-cid-* attributes. Copy them from live elements onto generated ones."""
    T = kit.T
    protos = {
        "p.bl-p": T.select_one("p.bl-p"), "ul.bl-ul": T.select_one("ul.bl-ul"), "li.bl-ul__item": T.select_one("li.bl-ul__item"),
        "section.article-body__section": T.select_one("section.article-body__section"),
        "h2.article-body__heading": T.select_one("h2.article-body__heading"),
        "[data-toc] li": T.select_one("[data-toc] li"), "[data-toc] a": T.select_one("[data-toc] a"),
    }
    for sel, proto in protos.items():
        for el in s.select(sel):
            for k in cid_of(proto):
                el[k] = proto[k]


ASSET_RE = re.compile(r"\.(avif|webp|jpe?g|png|svg|ico|woff2)$")


def fetch_asset(path):
    """Save one same-site asset under preview/assets/ and return its relative URL."""
    local = os.path.join(ROOT, "preview", "assets", path.lstrip("/"))
    if not os.path.exists(local):
        os.makedirs(os.path.dirname(local), exist_ok=True)
        subprocess.run(["curl", "-sfL", "-m", "40", "-o", local, SITE + path], check=False)
    return "assets/" + path.lstrip("/") if os.path.exists(local) else SITE + path


def localize(s, known_slugs=()):
    """Make the preview self-contained: local copies of images and fonts, absolute links for everything else."""
    for src in s.find_all("source"):
        src.decompose()
    for au in s.find_all(["audio", "video"]):
        au.decompose()
    for img in s.find_all("img"):
        img.attrs.pop("srcset", None); img.attrs.pop("sizes", None)
        if img.get("src", "").startswith("/"):
            img["src"] = fetch_asset(img["src"])
    for link in s.find_all("link"):
        href = link.get("href", "")
        if "preload" in (link.get("rel") or []):
            link.decompose()  # font preloads need CORS, which a local file cannot satisfy
            continue
        if href.startswith("/") and ASSET_RE.search(href):
            link["href"] = fetch_asset(href)
    for st in s.find_all("style"):
        if st.string and "url(" in st.string:
            st.string = re.sub(r'url\((["\']?)(/[^)"\']+)\1\)', lambda m: "url(%s%s%s)" % (m.group(1), fetch_asset(m.group(2)) if ASSET_RE.search(m.group(2)) else SITE + m.group(2), m.group(1)), st.string)
    for a in s.find_all("a"):
        href = a.get("href", "")
        m = re.match(r"/journal/([a-z0-9-]+)/$", href)
        if m and m.group(1) in known_slugs:
            a["href"] = m.group(1) + ".html"
        elif href.startswith("/"):
            a["href"] = SITE + href
    for f in s.find_all("form"):
        if f.get("action", "").startswith("/"):
            f["action"] = SITE + f["action"]


def wa_link(fm, placement):
    text = "%s (Ref %s-%s)" % (fm["waText"].rstrip(), fm["ref"], PLACEMENT_CODE[placement])
    return WA + urllib.parse.quote(text, safe="")


def render(path, kit, known_slugs=(), drafts=None, live=None):
    """Preview page by default. With `live` (see build_live.py) the same page is built for the real site:
    the live security policy and robots line stay, links stay root-relative, and pictures come from /media/."""
    drafts = drafts or {}
    art = parse(path)
    fm = art["fm"]
    slug, url = fm["slug"], "%s/journal/%s/" % (SITE, fm["slug"])
    s = copy.copy(kit.T)
    old_slug = "does-laser-hair-reduction-hurt"
    date_long = fm["dateLong"]

    # head
    s.title.string = fm["title"]
    s.find("meta", attrs={"name": "description"})["content"] = fm["description"]
    s.find("link", rel="canonical")["href"] = url
    if not live:
        s.find("meta", attrs={"name": "robots"})["content"] = "noindex, nofollow"
    for prop, val in (("og:title", fm["title"]), ("og:description", fm["description"]), ("og:url", url),
                      ("article:published_time", str(fm["date"])), ("article:modified_time", str(fm["date"]))):
        tag = s.find("meta", property=prop)
        if tag:
            tag["content"] = val
    csp = s.find("meta", attrs={"http-equiv": "content-security-policy"})
    if csp and not live:
        csp.decompose()  # the live policy only allows same-origin assets; a preview is a local file

    # schema: same graph as the live page, with this article's values
    ld = s.find("script", type="application/ld+json")
    g = json.loads(ld.string)
    txt = json.dumps(g).replace(old_slug, slug)
    g = json.loads(txt)
    for node in g["@graph"]:
        t = node.get("@type")
        if t == "BlogPosting":
            node.update(headline=fm["h1"], description=fm["description"], datePublished=str(fm["date"]), dateModified=str(fm["date"]))
            if live:
                node["image"] = SITE + live.share(fm["cover"])
        elif t in ("MedicalWebPage", "WebPage"):
            node.update(name=fm["h1"], description=fm["description"], dateModified=str(fm["date"]))
            if not fm.get("medical", True):
                node["@type"] = "WebPage"
        elif t == "BreadcrumbList":
            node["itemListElement"][-1]["name"] = fm["crumb"]
    if art["faq"]:
        g["@graph"].append({"@type": "FAQPage", "@id": url + "#faq", "url": url, "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", " ".join(q["a"]))}}
            for q in art["faq"]]})
    ld.string = json.dumps(g, ensure_ascii=False)

    main = s.find("main")
    # header
    crumbs = main.select(".crumbs__item")
    crumbs[-1].find("span").string = fm["crumb"]
    main.select_one(".article-head__tag").string = fm["tag"]
    meta = main.select_one(".article-head__meta")
    meta.find_all("span")[1].string = fm["readTime"]
    for t in main.select("time"):
        t["datetime"] = str(fm["date"]); t.string = date_long
    main.select_one("h1").string = smart(fm["h1"])
    main.select_one(".in-short__text").string = smart(fm["inShort"])
    cover = kit.assets["covers"].get(fm.get("coverFrom", ""))
    if live:
        live.cover(main.select_one(".article-head__media picture"), fm["cover"])
        live.share_tags(s, fm["cover"])
    elif cover:
        media = main.select_one(".article-head__media")
        media.clear(); media.append(frag(cover))
        media["data-preview-cover"] = "stand-in from /journal/%s/" % fm["coverFrom"]

    # opening + contents
    opening = main.select_one(".article-body__opening")
    opening.clear()
    n = 0
    for b in art["opening"]:
        if b["kind"] == "pick":
            opening.append(kit.make_pick(b["arg"], pairs(b["lines"]), n)); n += 1
        elif b["kind"] == "p":
            opening.append(kit.p(b["text"]))
    toc = main.select_one("[data-toc]")
    toc.clear()
    column = main.select_one(".article-body__column")
    for old in column.select("section.article-body__section"):
        old.decompose()
    first_fixed = column.select_one(".article-body__education")
    for sec in art["sections"]:
        sid = slugify(sec["h"])
        toc.append(frag('<li><a href="#%s">%s</a></li>' % (sid, html.escape(smart(sec["h"])))))
        el = frag('<section class="article-body__section" id="%s" aria-labelledby="%s-heading"><h2 class="t-section article-body__heading" id="%s-heading">%s</h2></section>'
                  % (sid, sid, sid, html.escape(smart(sec["h"])))).section
        for b in sec["blocks"]:
            k = b["kind"]
            if k == "p": el.append(kit.p(b["text"]))
            elif k == "ul": el.append(kit.ul(b["items"]))
            elif k == "comment": el.append(Comment(b["text"][4:-3]))
            elif k == "glance": el.append(kit.make_glance(pairs(b["lines"])))
            elif k == "myths": el.append(kit.make_myths(pairs(b["lines"])))
            elif k == "steps": el.append(kit.make_steps(pairs(b["lines"])))
            elif k == "compare": el.append(kit.make_compare(b["lines"]))
            elif k == "fit": el.append(kit.make_fit(b["arg"], b["lines"]))
            elif k == "note": el.append(kit.make_note(b["arg"], b["lines"]))
            elif k == "cta": el.append(kit.make_cta(b["arg"]))
            elif k == "ask": el.append(kit.make_ask(sid, b["arg"], b["lines"]))
            elif k == "pick": el.append(kit.make_pick(b["arg"], pairs(b["lines"]), n)); n += 1
            else: raise SystemExit("%s: unknown block %s" % (path, k))
        first_fixed.insert_before(el)
    first_fixed.string = fm.get("education", "This is general information, not medical advice. Suitability is assessed in consultation.")

    # sources
    src = column.select_one(".article-body__sources")
    if art["sources"]:
        lst = src.select_one("ul"); lst.clear()
        for x in art["sources"]:
            lst.append(frag('<li class="bl-ul__item">%s</li>' % inline(x)))
    else:
        src.decompose()

    # related doors + keep reading
    rel = main.select_one(".related__list")
    proto = copy.copy(rel.find("li")); rel.clear()
    rel["data-count"] = str(len(fm["related"]))
    for href in fm["related"]:
        title, line = (live.doors if live else {}).get(href) or kit.assets["doors"][href]
        li = copy.copy(proto)
        li.a["href"] = href
        li.select_one(".related__title").string = title
        li.select_one(".related__line").string = line
        rel.append(li)
    more = main.select_one(".jr-more__list")
    cproto = copy.copy(more.find("li")); more.clear()
    for item in fm["keepReading"]:
        href = "/journal/%s/" % item["slug"]
        if href in kit.assets["cards"]:
            more.append(frag(kit.assets["cards"][href]))
        elif live:
            more.append(live.card(copy.copy(cproto), drafts[item["slug"]]))
        else:  # another draft: its own headline and tag, and the card picture of its stand-in cover
            target = drafts.get(item["slug"], {})
            donor = kit.assets["cards"].get("/journal/%s/" % target.get("coverFrom", ""))
            li = frag(donor).li if donor else copy.copy(cproto)
            li.select_one(".jr-tag").string = target.get("tag", item["tag"])
            a = li.select_one(".jr-more__link"); a["href"] = href; a.string = smart(target.get("h1", item["title"]))
            li["data-preview-card"] = "stand-in picture"
            more.append(li)

    # questions and answers
    if art["faq"]:
        faq = copy.copy(kit.faq)
        lst = faq.select_one(".faq__list")
        fproto = copy.copy(lst.find("li")); lst.clear()
        for q in art["faq"]:
            li = copy.copy(fproto)
            li.select_one(".faq__q-text").string = smart(q["q"])
            set_html(li.select_one(".faq__a"), "".join("<p> %s </p>" % inline(a) for a in q["a"]))
            lst.append(li)
        main.select_one("section.desk").insert_before(faq)

    # enquiry links: one message per article, one code per placement
    for a in main.select('a[data-track="whatsapp_click"]'):
        pl = a.get("data-track-placement")
        if pl in PLACEMENT_CODE:
            a["href"] = wa_link(fm, pl)
    for a in main.select("a[data-track]"):
        if a.get("data-track-placement") in PLACEMENT_CODE:
            a["data-track-article"] = slug

    # Reserve links: the live booking form already forwards utm_source, utm_medium and utm_campaign to the lead record
    for a in main.select('.jr-cta a[href="/book/"], .article-body__rail a[href="/book/"]'):
        medium = "article-rail" if a.find_parent(class_="article-body__rail") else "article-cta"
        a["href"] = "/book/?utm_source=journal&utm_medium=%s&utm_campaign=%s" % (medium, str(fm["ref"]).lower())

    # preview marker
    if live:
        scope(s, kit)
        return s, art
    badge = ('<div style="position:fixed;left:12px;bottom:84px;z-index:99999;background:#1c1c1c;color:#fff;font:600 12px/1 system-ui,sans-serif;'
             'padding:8px 10px;border-radius:4px;opacity:.9;pointer-events:none">Preview · not live</div>')
    s.body.append(frag(badge))

    scope(s, kit)
    localize(s, known_slugs)

    out = os.path.join(ROOT, "preview", slug + ".html")
    open(out, "w", encoding="utf-8").write(str(s))
    return out, art


if __name__ == "__main__":
    kit = Kit()
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "[0-9][0-9]-*.md")))
    every = [f for f in sorted(glob.glob(os.path.join(ROOT, "[0-9][0-9]-*.md"))) if not os.path.basename(f).startswith("00")]
    known, drafts = set(), {}
    for f in every:
        m = re.match(r"---\n(.*?)\n---\n", open(f, encoding="utf-8").read(), re.S)
        fm = yaml.safe_load(m.group(1)) if m else {}
        if fm.get("slug"):
            known.add(fm["slug"]); drafts[fm["slug"]] = fm
    for f in files:
        if os.path.basename(f).startswith("00"):
            continue
        out, _ = render(f, kit, known, drafts)
        print("wrote", os.path.relpath(out, ROOT))
