#!/usr/bin/env python3
"""Small text-level edits to pages that are already live, so readers and search engines reach the new ones.

Reads fresh server copies, never a build. Each edit names the exact piece of text it expects and
stops if that text is missing or appears twice, so nothing else on the page can change.

Usage: python3 edit_live.py <folder with fresh server copies> <site output folder>
"""
import copy, glob, html, os, re, sys
import yaml
from bs4 import BeautifulSoup
import render as R
from build_live import Live, LIVE, SITE

DAY, DAY_LONG = "2026-12-23", "23 December 2026"
J = "/journal/"
ARROW = ('<svg class="icon text-link__arrow" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" focusable="false" aria-hidden="true" data-astro-cid-zgufigjl> '
         '<path d="M4 12h15" data-astro-cid-zgufigjl></path><path d="M13.5 6.5 19 12l-5.5 5.5" data-astro-cid-zgufigjl></path> </svg>')
ORDER = ["botox-cost-in-delhi", "prp-or-gfc-hair-treatment-delhi", "laser-hair-removal-cost-in-delhi", "which-doctor-for-hair-loss-delhi",
         "dark-circles-or-under-eye-hollows", "how-long-before-a-wedding-skin-treatments", "botox-for-men-delhi", "dermatologist-or-cosmetologist-delhi"]
JOURNAL_LINE = "What treatments cost in Delhi, which doctor to see, and how far ahead to plan. Please keep details of your own health for the consultation."
JOURNAL_DESC = "What Botox, laser and PRP cost in Delhi, which doctor to see for hair loss, and how to plan before a wedding. Plain guides from a clinic in West Delhi."


class Page:
    def __init__(self, src, out, name, path):
        self.f, self.path = os.path.join(out, path.strip("/"), "index.html"), path
        self.t = self.before = open(os.path.join(src, name), encoding="utf-8").read()
        assert "\r" not in self.t

    def swap(self, old, new, times=1):
        n = self.t.count(old)
        assert n == times, "%s: expected %d, found %d: %s" % (self.path, times, n, old[:90])
        self.t = self.t.replace(old, new)

    def link_after(self, href, new):
        """Add rows to the list of arrow links that holds `href`, right after it."""
        m = [x for x in re.finditer(r'<li data-astro-cid-zqo7psap><a class="text-link text-link--action" href="%s".*?</a></li>' % re.escape(href), self.t, re.S)]
        assert len(m) == 1, "%s: %d rows for %s" % (self.path, len(m), href)
        rows = "".join('<li data-astro-cid-zqo7psap><a class="text-link text-link--action" href="%s" data-astro-cid-zqo7psap="true" data-astro-cid-sgbxau74>'
                       '<span class="text-link__text" data-astro-cid-sgbxau74>%s</span>%s</a></li>' % (h, R.fmt(t), ARROW) for h, t in new)
        self.t = self.t[:m[0].end()] + rows + self.t[m[0].end():]

    def save(self):
        os.makedirs(os.path.dirname(self.f), exist_ok=True)
        open(self.f, "w", encoding="utf-8").write(self.t)
        print("%-52s %+6d characters" % (self.path, len(self.t) - len(self.before)))


def compact(markup):
    return re.sub(r'="" ?', lambda m: " " if m.group(0).endswith(" ") else "", markup).replace("/>", ">")


def journal_card(live, fm, lead_from=None, row_from=None):
    """A card in the shape of the page's own cards: `lead_from` for the first one, `row_from` for the rest."""
    li = lead_from or row_from
    pid = fm["card"] + "-4x5"
    sizes = "(min-width: 64rem) 18rem, (min-width: 48rem) 30vw, 60vw" if lead_from else "(min-width: 48rem) 6rem, 4.5rem"
    names = {"skin": "Skin", "men": "Men", "hair": "Hair", "laser": "Laser", "bridal": "Bridal"}
    li = re.sub(r'data-tags="[^"]*"', 'data-tags="%s"' % fm["filterTags"], li, count=1)
    li = re.sub(r'<time datetime="[^"]*"([^>]*)>[^<]*</time>', lambda m: '<time datetime="%s"%s>%s</time>' % (fm["date"], m.group(1), fm["dateLong"].replace(" ", "\xa0")), li, count=1)
    li = re.sub(r'(<p class="jl__tags t-label"[^>]*>)[^<]*', lambda m: m.group(1) + " · ".join(names[x] for x in fm["filterTags"].split()), li, count=1)
    li = re.sub(r'(<a class="jl__link" href=")[^"]*("[^>]*>)[^<]*', lambda m: m.group(1) + J + fm["slug"] + "/" + m.group(2) + R.fmt(fm["h1"]), li, count=1)
    li = re.sub(r'(<p class="jl__excerpt[^>]*>)[^<]*', lambda m: m.group(1) + R.fmt(fm["excerpt"]), li, count=1)
    pic = compact(live.sources(pid, sizes, keep=None if lead_from else 2) + live.img(pid))
    return re.sub(r'(?s)(<picture class="lv-media__picture"[^>]*>).*?(</picture>)', lambda m: m.group(1) + " " + pic + " " + m.group(2), li, count=1)


def demote(lead, row):
    """Turn the present lead card into an ordinary one, keeping its own words and picture."""
    s = BeautifulSoup(lead, "html.parser")
    fm = {"tags": re.search(r'data-tags="([^"]*)"', lead).group(1)}
    out = re.sub(r'data-tags="[^"]*"', 'data-tags="%s"' % fm["tags"], row, count=1)
    for pat in (r'<time datetime="[^"]*"[^>]*>[^<]*</time>', r'<p class="jl__tags t-label"[^>]*>[^<]*', r'<a class="jl__link" href="[^"]*"[^>]*>[^<]*'):
        out = re.sub(pat, lambda m: re.search(pat, lead).group(0), out, count=1)
    out = re.sub(r'(<p class="jl__excerpt[^>]*>)[^<]*', lambda m: m.group(1) + re.search(r'<p class="jl__excerpt[^>]*>([^<]*)', lead).group(1), out, count=1)
    pic = re.search(r'(?s)<picture class="lv-media__picture"[^>]*>(.*?)</picture>', lead).group(1).replace("(min-width: 64rem) 18rem, (min-width: 48rem) 30vw, 60vw", "(min-width: 48rem) 6rem, 4.5rem")
    return re.sub(r'(?s)(<picture class="lv-media__picture"[^>]*>).*?(</picture>)', lambda m: m.group(1) + pic + m.group(2), out, count=1)


def journal(p, live, fms):
    i = p.t.index('<ol class="jl__list"')
    j = p.t.index("</ol>", i)
    cards = re.findall(r'(?s)<li class="jl__item.*?</li>', p.t[i:j])
    lead, row = cards[0], cards[1]
    assert "jl__item--lead" in lead and "jl__item--lead" not in row
    new = [journal_card(live, fms[ORDER[0]], lead_from=lead)] + [journal_card(live, fms[s], row_from=row) for s in ORDER[1:]] + [demote(lead, row)]
    p.swap(lead, "".join(new))
    p.swap("Plain guides to facials, first consultations, pre-bridal planning and the steam room. Please keep details of your own health for the consultation.", JOURNAL_LINE)
    p.swap("Plain guides to facials, first consultations, pre-bridal planning and the steam room, from a skin clinic and salon at Subhash Nagar metro, West Delhi.", JOURNAL_DESC, 3)


def skin(p, live):
    rows = re.findall(r'(?s)<li class="trows__item"[^>]*>.*?</li>', p.t)
    rows = [r for r in rows if 'rooms-treatment-name-' in r]
    assert len(rows) == 7
    fresh = []
    for q in sorted(live.pages, key=lambda q: q["path"]):
        r = re.sub(r'href="[^"]*"', 'href="%s"' % q["path"], rows[0], count=1)
        r = re.sub(r'(<h4 class="trow__name"[^>]*>)[^<]*', lambda m: m.group(1) + R.fmt(q["name"]), r, count=1)
        r = re.sub(r'(<p class="trow__line"[^>]*>)[^<]*', lambda m: m.group(1) + R.fmt(q["answerFirst"]), r, count=1)
        pic = compact(live.sources(q["pictures"]["thumb"], "(min-width: 48rem) 6rem, 4.5rem", keep=2) + live.img(q["pictures"]["thumb"]))
        r = re.sub(r'(?s)(<picture class="lv-media__picture"[^>]*>).*?(</picture>)', lambda m: m.group(1) + " " + pic + " " + m.group(2), r, count=1)
        fresh.append(r)
    ordered = [rows[0]] + fresh + rows[1:]
    out = []
    for n, r in enumerate(ordered):
        r = re.sub(r'rooms-treatment-(name|line)-\d+', lambda m: "rooms-treatment-%s-%d" % (m.group(1), n), r)
        out.append(re.sub(r'data-num="\d+"', 'data-num="%02d"' % (n + 1), r))
    a, b = p.t.index(rows[0]), p.t.index(rows[-1]) + len(rows[-1])
    gap = p.t[a + len(rows[0]):p.t.index(rows[1])]
    p.t = p.t[:a] + gap.join(out) + p.t[b:]
    first = re.search(r'(?s)<li class="menu__row"[^>]*>(?:(?!</li>).)*?href="/skin/consultation/".*?</li>', p.t).group(0)
    p.swap(first, first + "".join(re.sub(r'(<a class="menu__name" href=")[^"]*("[^>]*>)[^<]*', lambda m: m.group(1) + q["path"] + m.group(2) + R.fmt(q["name"]), first) for q in sorted(live.pages, key=lambda q: q["path"])))
    p.swap('"dateModified":"2026-10-27"', '"dateModified":"%s"' % DAY)
    p.swap("Updated 27\xa0October\xa02026" if "Updated 27\xa0October\xa02026" in p.t else "Updated 27 October 2026", "Updated " + DAY_LONG)


def texts(src, out, live, fms, changed):
    """Sitemap and the two plain-text files."""
    new = [J + s + "/" for s in fms] + [q["path"] for q in live.pages]
    t = open(os.path.join(src, "sitemap-0.xml"), encoding="utf-8").read()
    rows = dict(re.findall(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>", t))
    assert len(rows) == t.count("<url>") == 53
    rows.update({SITE + x: DAY for x in new + changed})
    head = t[:t.index("<url>")]
    open(os.path.join(out, "sitemap-0.xml"), "w", encoding="utf-8").write(head + "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % x for x in sorted(rows.items())) + "</urlset>")
    t = open(os.path.join(src, "sitemap-index.xml"), encoding="utf-8").read()
    assert t.count("<lastmod>2026-12-05</lastmod>") == 1
    open(os.path.join(out, "sitemap-index.xml"), "w", encoding="utf-8").write(t.replace("2026-12-05", DAY))

    plain = lambda x: R.smart(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", x))
    for name in ("llms.txt", "llms-full.txt"):
        t = open(os.path.join(src, name), encoding="utf-8").read()
        def sub(a, b):
            nonlocal t
            assert t.count(a) == 1, (name, t.count(a), a[:70])
            t = t.replace(a, b)
        sub("Last updated: 5 December 2026", "Last updated: " + DAY_LONG)
        sub("- Anti-wrinkle injections (by a doctor only)\n- Dermal fillers (by a doctor only)\n", "")
        if name == "llms.txt":
            line = next(x for x in t.split("\n") if x.startswith("- [Skin consultation]"))
            sub(line, line + "".join("\n- [%s](%s): %s" % ("Botox and anti-wrinkle injections" if "wrinkle" in q["path"] else q["name"], SITE + q["path"], plain(q["description"])) for q in live.pages))
            sub("## Journal\n\n", "## Journal\n\n" + "".join("- [%s](%s): %s\n" % (plain(fms[s]["h1"]), SITE + J + s + "/", plain(fms[s]["description"])) for s in ORDER))
            sub("- [Journal](%s/journal/): Plain guides to facials, first consultations, pre-bridal planning and the steam room, from a skin clinic and salon at Subhash Nagar metro, West Delhi." % SITE, "- [Journal](%s/journal/): %s" % (SITE, JOURNAL_DESC))
        else:
            sub("We don't name devices or brands on this site.", "We don't name our device or its brand on this site.")
            block = ""
            for q in live.pages:
                block += "## %s\n\n%s\n\n%s\n\n%s\n\n### Questions\n\n%s\n\n" % (q["h1"], SITE + q["path"], plain(q["overview"]["answer"]),
                    "\n".join("- %s: %s" % (a, plain(b)) for a, b in q["glance"]), "\n\n".join("Q: %s\nA: %s" % (plain(x["q"]), plain(x["a"])) for x in q["faq"]))
            sub("## Medical facials, planned around you\n", block + "## Medical facials, planned around you\n")
            block = ""
            for s in ORDER:
                body = open(os.path.join(LIVE, s + ".md"), encoding="utf-8").read()
                qa = re.findall(r"(?s)### ([^\n]+)\n(.*?)(?=\n### |\Z)", re.search(r"(?s)\n:::faq\n(.*?)\n:::", body).group(1))
                assert len(qa) >= 4
                block += "## %s\n\n%s\n\n%s\n\n### Questions\n\n%s\n\n" % (plain(fms[s]["h1"]), SITE + J + s + "/", plain(fms[s]["inShort"]), "\n\n".join("Q: %s\nA: %s" % (plain(a.strip()), plain(b.strip())) for a, b in qa))
            sub("## Choosing a laser hair reduction clinic in West Delhi: what to ask\n", block + "## Choosing a laser hair reduction clinic in West Delhi: what to ask\n")
        open(os.path.join(out, name), "w", encoding="utf-8").write(t)
    print("sitemap: %d addresses" % len(rows))


def main(src, out):
    live = Live()
    fms = {}
    for f in glob.glob(os.path.join(LIVE, "*.md")):
        fm = yaml.safe_load(re.match(r"---\n(.*?)\n---\n", open(f, encoding="utf-8").read(), re.S).group(1))
        fms[fm["slug"]] = fm
    assert set(ORDER) == set(fms)
    pages = []

    def page(name, path):
        p = Page(src, out, name, path)
        pages.append(p)
        return p

    p = page("home.html", "/")
    for name, href in (("Anti-wrinkle injections", "/skin/anti-wrinkle-injections/"), ("Dermal fillers", "/skin/dermal-fillers/")):
        p.swap('<span class="menu__plain">%s</span>' % name, '<a class="text-link text-link--inline menu__link" href="%s" data-astro-cid-sgbxau74><span class="text-link__text" data-astro-cid-sgbxau74>%s</span></a>' % (href, name))
    journal(page("journal.html", "/journal/"), live, fms)
    skin(page("skin.html", "/skin/"), live)

    page("hair.html", "/hair/").link_after("/first-visit/", [(J + "which-doctor-for-hair-loss-delhi/", "Which doctor to see for hair loss"), (J + "prp-or-gfc-hair-treatment-delhi/", "PRP or GFC, and what each costs in Delhi")])
    for n in ("prp", "gfc"):
        page("hair__%s.html" % n, "/hair/%s/" % n).link_after("/first-visit/", [(J + "prp-or-gfc-hair-treatment-delhi/", "PRP or GFC, and what each costs in Delhi")])
    page("laser.html", "/laser/").link_after("/journal/first-consultation-questions/", [(J + "laser-hair-removal-cost-in-delhi/", "What laser hair removal costs in Delhi")])
    page("laser__beard.html", "/laser/beard/").link_after("/laser/", [(J + "laser-hair-removal-cost-in-delhi/", "What laser hair removal costs in Delhi")])
    page("bridal.html", "/bridal/").link_after("/journal/pre-bridal-timeline-winter-wedding/", [(J + "how-long-before-a-wedding-skin-treatments/", "How long before a wedding to book each treatment")])
    page("skin__consultation.html", "/skin/consultation/").link_after("/journal/first-consultation-questions/", [(J + "dermatologist-or-cosmetologist-delhi/", "Dermatologist or cosmetologist?")])
    page("skin__pigmentation.html", "/skin/pigmentation/").link_after("/first-visit/", [(J + "dark-circles-or-under-eye-hollows/", "Dark circles or under-eye hollows?")])
    p = page("men.html", "/men/")
    old = '<li class="bl-ul__item" data-astro-cid-zqo7psap>Beard line or hair fall: <a href="/first-visit/">the first visit</a>.</li>'
    p.swap(old, old + '<li class="bl-ul__item" data-astro-cid-zqo7psap>Thinking about Botox: <a href="%sbotox-for-men-delhi/">the dose, the look and the cost</a>.</li>' % J)

    # The new pages say "Botox", so "we don't name brands on this site" would no longer be true.
    for name, path, n in (("faq.html", "/faq/", 1), ("body__fat-freezing.html", "/body/fat-freezing/", 2)):
        page(name, path).swap("We don’t name devices or brands on this site.", "We don’t name our device or its brand on this site.", n)

    p = page("pre.html", "/journal/pre-bridal-timeline-winter-wedding/")
    p.swap("We do not put clinical timings on a website, because they depend on the skin in front of the doctor.",
           'Your own dates depend on the skin in front of the doctor. For a starting point, see <a href="%show-long-before-a-wedding-skin-treatments/">how long before a wedding to book each treatment</a>.' % J)
    p.swap('"dateModified":"2026-11-11"', '"dateModified":"%s"' % DAY, 2)
    p.swap('article:modified_time" content="2026-11-11"', 'article:modified_time" content="%s"' % DAY)
    p.t, n = re.subn(r'<time datetime="2026-11-11"([^>]*)>Updated [^<]*</time>', lambda m: '<time datetime="%s"%s>Updated %s</time>' % (DAY, m.group(1), DAY_LONG.replace(" ", "\xa0")), p.t)
    assert n == 1
    for p in pages:
        p.save()
    texts(src, out, live, fms, [p.path for p in pages])


if __name__ == "__main__":
    main(*sys.argv[1:3])
