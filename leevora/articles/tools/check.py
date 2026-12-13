#!/usr/bin/env python3
"""Check journal article sources against the live journal's conventions.

Usage: python3 check.py [file.md ...]   (no arguments = every article)
Exit code 1 if any article has an ERROR. WARN lines are judgement calls.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

HERE, ROOT = R.HERE, R.ROOT
LIVE = {u.strip().replace(R.SITE, "") for u in open(os.path.join(HERE, "live-urls.txt")) if u.strip()}
DOORS = json.load(open(os.path.join(HERE, "assets.json")))["doors"]
REQUIRED = ["title", "description", "slug", "tag", "h1", "crumb", "readTime", "date", "dateLong", "inShort",
            "coverFrom", "waText", "ref", "primaryKeyword", "related", "keepReading"]
BANNED = [r"\bguarantee", r"\bpainless\b", r"\bmiracle", r"\b100\s?%", r"\bbest\b", r"\bcure[sd]?\b", r"\bsafe and effective\b",
          r"\bno side effects\b", r"\bpermanent(ly)? (hair )?removal\b", r"\binstant(ly)?\b", r"\bworld[- ]class\b", r"\bstate[- ]of[- ]the[- ]art\b"]
MONEY = r"(₹|\bRs\.?\s?\d|\bINR\b|\brupees?\b|\b\d+\s?(k|lakh)\b)"


def words(t):
    return len(re.findall(r"[A-Za-z0-9’'-]+", t))


def text_of(art):
    out = [art["fm"]["inShort"]]
    def blocks(bs):
        for b in bs:
            if b["kind"] in ("p",): out.append(b["text"])
            elif b["kind"] == "ul": out.extend(b["items"])
            elif b["kind"] == "comment": pass
            else: out.append(b.get("arg", "")); out.extend(b.get("lines", []))
    blocks(art["opening"])
    for s in art["sections"]:
        out.append(s["h"]); blocks(s["blocks"])
    for q in art["faq"]:
        out.append(q["q"]); out.extend(q["a"])
    return re.sub(r"\]\([^)]+\)", "]", "\n".join(out))


def check(path, slugs, refs):
    E, W = [], []
    art = R.parse(path)
    fm = art["fm"]
    for k in REQUIRED:
        if k not in fm: E.append("frontmatter: missing %s" % k)
    if E: return E, W, 0
    n = len(fm["title"])
    if n > 60: E.append("title is %d chars (max 60)" % n)
    n = len(fm["description"])
    if not 120 <= n <= 160: E.append("description is %d chars (120-160)" % n)
    if len(fm["h1"]) > 70: E.append("h1 over 70 chars")
    if len(fm["crumb"]) > 28: E.append("crumb over 28 chars")
    n = words(fm["inShort"])
    if not 35 <= n <= 65: E.append("inShort is %d words (35-65)" % n)
    if not re.fullmatch(r"[A-Z]{3,4}", str(fm["ref"])): E.append("ref must be 3-4 capital letters")
    if refs.get(fm["ref"], path) != path: E.append("ref %s already used by %s" % (fm["ref"], os.path.basename(refs[fm["ref"]])))
    refs[fm["ref"]] = path
    if not fm["waText"].startswith("Hello Leevora Aesthetics,") or len(fm["waText"]) > 130: E.append("waText must start 'Hello Leevora Aesthetics,' and stay under 130 chars")
    if fm["coverFrom"] not in R.Kit.assets_static()["covers"]: E.append("coverFrom is not a live journal slug")
    if not 2 <= len(fm["related"]) <= 4: E.append("related needs 2-4 doors")
    for h in fm["related"]:
        if h not in DOORS: E.append("related door %s has no saved title/line in assets.json" % h)
    if len(fm["keepReading"]) != 3: E.append("keepReading needs exactly 3 items")
    for it in fm["keepReading"]:
        if "/journal/%s/" % it["slug"] not in LIVE and it["slug"] not in slugs: E.append("keepReading slug %s is neither live nor a draft" % it["slug"])
        if it["slug"] == fm["slug"]: E.append("keepReading links to itself")

    picks = [b for b in art["opening"] if b["kind"] == "pick"]
    if len(picks) != 1: E.append("opening needs exactly one :::pick (found %d)" % len(picks))
    for b in picks:
        rows = R.pairs(b["lines"])
        if len(rows) != 3: E.append("pick needs 3 rows")
        for chip, panel in rows:
            if len(chip) > 28: E.append("pick chip over 28 chars: %s" % chip)
            if not panel or words(panel) > 45: E.append("pick panel empty or over 45 words: %s" % chip)

    secs = art["sections"]
    if not 6 <= len(secs) <= 8: E.append("%d sections (6-8)" % len(secs))
    count = {"glance": 0, "cta": 0, "ask": 0}
    for s in secs:
        if not s["h"].endswith("?"): E.append("heading is not a question: %s" % s["h"])
        if len(s["h"]) > 40: E.append("heading over 40 chars: %s" % s["h"])
        if not s["blocks"] or s["blocks"][0]["kind"] != "p": E.append("section must open with a direct answer paragraph: %s" % s["h"])
        elif words(s["blocks"][0]["text"]) > 45: W.append("opening answer over 45 words: %s" % s["h"])
        for b in s["blocks"]:
            k = b["kind"]
            if k in count: count[k] += 1
            if k == "glance":
                rows = R.pairs(b["lines"])
                if not 3 <= len(rows) <= 4: E.append("glance needs 3-4 tiles")
                for a, t in rows:
                    if len(a) > 16 or len(t) > 30 or not t: E.append("glance tile too long (label 16, text 30): %s :: %s" % (a, t))
            if k == "cta" and len(b["arg"]) > 110: E.append("cta text over 110 chars")
            if k == "ask" and not 4 <= len(b["lines"]) <= 6: E.append("ask needs 4-6 questions")
            if k == "steps":
                rows = R.pairs(b["lines"])
                if not 3 <= len(rows) <= 5: E.append("steps needs 3-5 rows")
                for a, t in rows:
                    if len(a) > 30 or not t: E.append("step title over 30 chars or no text: %s" % a)
            if k == "myths":
                for a, t in R.pairs(b["lines"]):
                    if not t: E.append("myth without a fact: %s" % a)
            if k == "fit":
                plus = [x for x in b["lines"] if x.strip().startswith("+")]; minus = [x for x in b["lines"] if x.strip().startswith("-")]
                if not (2 <= len(plus) <= 5 and 2 <= len(minus) <= 5): E.append("fit needs 2-5 items per side")
            if k == "compare":
                rows = [x for x in b["lines"] if not re.match(r"^\s*\|?[\s:|-]+\|?\s*$", x)]
                cols = {len(x.strip().strip("|").split("|")) for x in rows}
                if len(cols) != 1 or not cols <= {3, 4}: E.append("compare table needs 2 or 3 data columns, same in every row")
            if k == "note" and (not b["arg"].split(" ")[0] in ("blush", "butter") or not b["lines"]): E.append("note needs a tone (blush|butter), a title and text")
    for k, v in count.items():
        if v != 1: E.append("needs exactly one :::%s (found %d)" % (k, v))
    if not 3 <= len(art["faq"]) <= 5: E.append("faq needs 3-5 questions (found %d)" % len(art["faq"]))
    for q in art["faq"]:
        if not q["a"]: E.append("faq without answer: %s" % q["q"])
    if not 2 <= len(art["sources"]) <= 5: E.append("sources needs 2-5 items (found %d)" % len(art["sources"]))
    for x in art["sources"]:
        if "Accessed 13 December 2026." not in x or not re.search(r"\]\(https://", x): E.append("source needs a link and 'Accessed 13 December 2026.': %s" % x[:60])

    raw = open(path, encoding="utf-8").read()
    body = text_of(art)
    for m in re.finditer(MONEY, body): E.append("price figure: %s" % m.group(0))
    if "—" in raw or " – " in raw: E.append("em or en dash used as punctuation")
    for pat in BANNED:
        for m in re.finditer(pat, body, re.I): W.append("check wording: '%s' in …%s…" % (m.group(0), body[max(0, m.start() - 40):m.end() + 30].replace("\n", " ")))
    for href in re.findall(r"\]\((/[^)\s]*)\)", raw):
        base = href.split("#")[0]
        m = re.match(r"/journal/([a-z0-9-]+)/$", base)
        if base not in LIVE and not (m and m.group(1) in slugs): E.append("internal link not on the live site or in drafts: %s" % href)
    if "wa.me" in raw or "tel:" in raw: E.append("no hand-written WhatsApp or phone links; the components add them")
    internal = len(re.findall(r"\]\(/", raw))
    if internal < 3: W.append("only %d internal links in the body (aim for 3-6)" % internal)
    wc = words(body)
    if not 800 <= wc <= 1350: E.append("%d words (800-1,350 including components and Q&A)" % wc)
    if fm["primaryKeyword"].lower() not in (fm["title"] + " " + fm["description"] + " " + fm["h1"] + " " + fm["inShort"]).lower():
        W.append("primaryKeyword not found in title, description, h1 or inShort")
    return E, W, wc


if __name__ == "__main__":
    every = [f for f in sorted(glob.glob(os.path.join(ROOT, "[0-9][0-9]-*.md"))) if not os.path.basename(f).startswith("00")]
    slugs = set()
    for f in every:
        m = re.search(r'^slug:\s*"?([a-z0-9-]+)', open(f, encoding="utf-8").read(), re.M)
        if m: slugs.add(m.group(1))
    files = [os.path.abspath(f) for f in sys.argv[1:]] or every
    refs, bad = {}, 0
    for f in every:  # register refs of the other files so duplicates are caught
        if f not in files:
            m = re.search(r'^ref:\s*"?([A-Z]+)', open(f, encoding="utf-8").read(), re.M)
            if m: refs[m.group(1)] = f
    for f in files:
        try:
            E, W, wc = check(f, slugs, refs)
        except Exception as ex:  # old-format file or parse failure
            E, W, wc = ["cannot parse: %s" % ex], [], 0
        print("%s  %s  %d words" % ("FAIL" if E else "ok  ", os.path.basename(f), wc))
        for x in E: print("   ERROR", x)
        for x in W: print("   warn ", x)
        bad += bool(E)
    sys.exit(1 if bad else 0)
