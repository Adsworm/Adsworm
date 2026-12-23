#!/usr/bin/env python3
"""Build the new Leevora pages for the real site.

Articles come from live/*.md, treatment pages from live/pages/*.yaml, pictures from
live/media-index.json (see make_media.py). Every page is cloned from a saved live page of
the same kind, so the design, the booking form, the tracking and the security policy are
the live site's own. Existing pages are not touched here: see edit_live.py.

Usage: python3 build_live.py <folder with saved live pages> <site output folder>
"""
import base64, copy, glob, hashlib, html, json, os, re, sys
import yaml
from bs4 import BeautifulSoup
import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.join(os.path.dirname(HERE), "live")
SITE = R.SITE
PIC = "data-astro-cid-m6ndiecb"
DOORS = {  # lines are the site's own wording for these pages
    "/skin/": ("Skin", "Consultations and medical treatments, each starting with a conversation."),
    "/skin/pigmentation/": ("Pigmentation", "Changes in skin colour, looked at in good light."),
    "/bridal/": ("Bridal", "Skin, hair and salon appointments, planned around the wedding date."),
    "/men/": ("Men", "A haircut, a facial or laser on the beard line, and a steam room."),
}
COVER_TALL = "(min-width: 80rem) 30rem, (min-width: 64rem) 26rem, (min-width: 48rem) 17rem, 100vw"


class Live:
    def __init__(self):
        m = json.load(open(os.path.join(LIVE, "media-index.json"), encoding="utf-8"))
        self.pics, self.shares = m["pictures"], m["share"]
        self.pages = [yaml.safe_load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(LIVE, "pages", "*.yaml")))]
        self.doors = dict(DOORS)
        for p in self.pages:
            self.doors[p["path"]] = (p["name"], p["answerFirst"])

    # ---- pictures
    def sources(self, pid, sizes, media=None, keep=None):
        e = self.pics[pid]
        out = ""
        for ext in ("avif", "webp"):
            rows = e[ext][:keep] if keep else e[ext]
            out += '<source %s=""%s type="image/%s" srcset="%s" sizes="%s" width="%d" height="%d"/>' % (
                PIC, ' media="%s"' % media if media else "", ext, ", ".join("%s %dw" % (u, w) for u, w in rows), sizes, e["w"], e["h"])
        return out

    def img(self, pid, eager=False):
        e = self.pics[pid]
        load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        return '<img %s="" class="lv-media__img reveal-media" src="%s" width="%d" height="%d" alt="%s" %s/>' % (
            PIC, e["jpg"], e["w"], e["h"], html.escape(e["alt"]), load)

    def fill(self, picture, markup):
        picture.clear()
        picture.append(BeautifulSoup(markup, "html.parser"))

    def cover(self, picture, pid):
        self.fill(picture, self.sources(pid + "-16x9", "100vw", "(max-width: 47.99rem)") + self.sources(pid + "-4x5", COVER_TALL) + self.img(pid + "-4x5", True))

    def card(self, li, fm):
        self.fill(li.find("picture"), self.sources(fm["cover"] + "-16x9", "(min-width: 48rem) 22rem, 100vw") + self.img(fm["cover"] + "-16x9"))
        li.select_one(".jr-tag").string = fm["tag"]
        a = li.select_one(".jr-more__link")
        a["href"] = "/journal/%s/" % fm["slug"]
        a.string = R.smart(fm["h1"])
        return li

    # ---- share image
    def share(self, pid):
        return self.shares[pid.split("-")[0]]

    def share_tags(self, s, pid):
        url = SITE + self.share(pid)
        alt = next(v["alt"] for k, v in self.pics.items() if k.startswith(pid.split("-")[0] + "-"))
        alt = alt.rstrip(".") + ". Above it, the Leevora wordmark in dark green on an ivory band."
        for attrs, val in ((dict(property="og:image"), url), (dict(property="og:image:alt"), alt),
                           (dict(attrs={"name": "twitter:image"}), url), (dict(attrs={"name": "twitter:image:alt"}), alt)):
            s.find("meta", **attrs)["content"] = val


def like(proto, markup):
    """New nodes carry the scoping attributes of the live node they replace, links included."""
    cids = R.cid_of(proto)
    a = proto.find("a")
    acids = R.cid_of(a) if a else cids
    el = BeautifulSoup(markup, "html.parser")
    for link in el.find_all("a"):
        for k in acids:
            link[k] = ""
    return el


def text_into(node, md):
    new = like(node, R.inline(md))
    node.clear()
    node.append(new)


def refill(parent, selector, values, put):
    """Repeat the first matching child once per value."""
    items = parent.select(selector)
    proto = copy.copy(items[0])
    anchor = items[0]
    fresh = []
    for i, v in enumerate(values):
        el = copy.copy(proto)
        put(el, v, i)
        fresh.append(el)
    for el in fresh:
        anchor.insert_before(el)
    for old in items:
        old.decompose()


def treatment(p, live, pages_dir, rows, articles):
    s = BeautifulSoup(open(os.path.join(pages_dir, "skin__chemical-peels.html"), encoding="utf-8").read(), "html.parser")
    url = SITE + p["path"]
    s.title.string = p["title"]
    s.find("meta", attrs={"name": "description"})["content"] = p["description"]
    s.find("link", rel="canonical")["href"] = url
    for prop, val in (("og:title", p["title"]), ("og:description", p["description"]), ("og:url", url)):
        s.find("meta", property=prop)["content"] = val
    live.share_tags(s, p["pictures"]["share"])

    ld = s.find("script", type="application/ld+json")
    g = json.loads(ld.string.replace("/skin/chemical-peels/", p["path"]))
    for n in g["@graph"]:
        t = n["@type"]
        if t == ["Service", "MedicalProcedure"]:
            n.update(name=p["schemaName"], serviceType=p["schemaName"], description=p["overview"]["answer"], image=SITE + live.share(p["pictures"]["share"]))
        elif t == "MedicalWebPage":
            n.update(name=p["h1"], description=p["description"], dateModified=p["date"])
        elif t == "BreadcrumbList":
            n["itemListElement"][-1]["name"] = p["name"]
        elif t == "FAQPage":
            n["mainEntity"] = [{"@type": "Question", "name": R.smart(q["q"]), "acceptedAnswer": {"@type": "Answer", "text": R.smart(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", q["a"]))}} for q in p["faq"]]
    ld.string = json.dumps(g, ensure_ascii=False)

    m = s.find("main")
    m.select(".crumbs__item")[-1].find("span").string = p["name"]
    m.select_one(".hero__label").string = p["label"]
    m.select_one(".hero__line").string = R.smart(p["h1"])
    m.select_one(".hero__text .answer-first").string = R.smart(p["answerFirst"])
    for sel, key, sizes, eager in (
            (".hero__media", "hero", "(min-width: 99rem) 26rem, (min-width: 64rem) 30vw, calc(100vw - 3rem)", True),
            (".ov__media", "overview", "(min-width: 99rem) 30rem, (min-width: 64rem) 33vw, 100vw", False),
            (".check__media", "check", "(min-width: 99rem) 30rem, (min-width: 64rem) 33vw, 100vw", False)):
        pid = p["pictures"][key]
        live.fill(m.select_one(sel + " picture"), live.sources(pid, sizes) + live.img(pid, eager))
    m.select_one("#overview-heading").string = R.smart(p["overview"]["heading"])
    m.select_one("#overview-answer").string = R.smart(p["overview"]["answer"])
    text_into(m.select_one(".ov__body p.bl-p"), p["overview"]["body"])

    for row, (label, value) in zip(m.select(".glance__row"), p["glance"]):
        dt = row.select_one(".glance__label")
        dt.contents[-1].replace_with(" %s " % label)
        row.select_one(".glance__text").string = R.smart(value)
    m.select_one(".reviewed__updated").string = "Updated " + p["dateLong"]

    def put_step(el, v, i):
        el.select_one(".psteps__num").string = "%02d" % (i + 1)
        el.select_one(".psteps__title").string = R.smart(v[0])
        el.select_one(".psteps__text").string = R.smart(v[1])
    steps = m.select("li.psteps__step")
    assert len(steps) == len(p["steps"]), "the step icons are drawn for four steps"
    for i, (el, v) in enumerate(zip(steps, p["steps"])):
        put_step(el, v, i)

    refill(m.select_one(".chips__list"), "li.chips__chip", p["suits"], lambda el, v, i: setattr(el, "string", R.smart(v)))
    text_into(m.select_one(".check__intro p.bl-p"), p["before"]["intro"])
    refill(m.select_one(".check__list"), "li.check__item", p["before"]["ask"], lambda el, v, i: setattr(el.find_all("span")[-1], "string", R.smart(v)))
    m.select_one("#service-notes .ruled__heading").string = R.smart(p["notes"]["heading"])
    refill(m.select_one("#service-notes ul.bl-ul"), "li.bl-ul__item", p["notes"]["items"], lambda el, v, i: text_into(el, v))

    # related rows: a row that exists somewhere on the live site is reused whole, a new one gets its own picture
    lst = m.select_one("#related .trows__list")
    proto = copy.copy(lst.select_one("li.trows__item"))
    lst.clear()
    for i, href in enumerate(p["related"]):
        if href in rows:
            li = BeautifulSoup(rows[href], "html.parser").li
        else:
            li = copy.copy(proto)
            if href.startswith("/journal/"):
                fm = articles[href.split("/")[2]]
                name, line, pid = fm["h1"], fm["excerpt"], fm["card"] + "-4x5"
            else:
                q = next(x for x in live.pages if x["path"] == href)
                name, line, pid = q["name"], q["answerFirst"], q["pictures"]["thumb"]
            li.select_one(".trow__name").string = R.smart(name)
            li.select_one(".trow__line").string = R.smart(line)
            live.fill(li.find("picture"), live.sources(pid, "(min-width: 48rem) 6rem, 4.5rem", keep=2) + live.img(pid))
        a = li.select_one("a.trow")
        a["href"] = href
        a["aria-labelledby"] = "related-rows-name-%d related-rows-line-%d" % (i, i)
        li.select_one(".trow__num")["data-num"] = "%02d" % (i + 1)
        old = li.select_one(".trow__name")
        old.name = "h3"
        old["id"] = "related-rows-name-%d" % i
        li.select_one(".trow__line")["id"] = "related-rows-line-%d" % i
        lst.append(li)

    def put_q(el, v, i):
        el.select_one(".faq__q-text").string = R.smart(v["q"])
        text_into(el.select_one(".faq__a p"), v["a"])
    refill(m.select_one("#questions .faq__list"), "li.faq__item", p["faq"], put_q)

    form = m.select_one("form.lead__form")
    it = form.select_one('input[name="interest"]')
    it["value"] = it["data-option"] = p["interest"]
    form.select_one('input[name="page"]')["value"] = p["path"]
    return s


def rows_library(pages_dir):
    lib = {}
    for f in sorted(glob.glob(os.path.join(pages_dir, "*.html"))):
        for li in BeautifulSoup(open(f, encoding="utf-8").read(), "html.parser").select("li.trows__item"):
            a = li.select_one("a.trow")
            if li.find("picture") and li.select_one(".trow__line"):
                lib.setdefault(a["href"], str(li))
    return lib


def write(out, path, s):
    f = os.path.join(out, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write(str(s))
    return f


def main(pages_dir, out):
    kit, live = R.Kit(), Live()
    files = sorted(glob.glob(os.path.join(LIVE, "*.md")))
    fms = {}
    for f in files:
        fm = yaml.safe_load(re.match(r"---\n(.*?)\n---\n", open(f, encoding="utf-8").read(), re.S).group(1))
        fms[fm["slug"]] = fm
    done = []
    for f in files:
        s, art = R.render(f, kit, set(fms), fms, live=live)
        done.append(write(out, "/journal/%s/" % art["fm"]["slug"], s))
    rows = rows_library(pages_dir)
    for p in live.pages:
        done.append(write(out, p["path"], treatment(p, live, pages_dir, rows, fms)))
    for f in done:
        print("%7d  %s" % (os.path.getsize(f), os.path.relpath(f, out)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
