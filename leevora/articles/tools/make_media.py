#!/usr/bin/env python3
"""Make the covers, card pictures and share images for the new journal pages.

Every picture is a crop of one that is already on the live site, so nothing new
is shown. Files get a content hash in their name because the server caches
pictures for a year.

Usage: python3 make_media.py <folder with saved live pages> <picture cache> <site output folder>
"""
import hashlib, io, json, os, re, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.join(os.path.dirname(HERE), "live")
SITE = "https://leevoraaesthetics.com"
WIDE, TALL = [480, 800, 1200], [288, 640, 960]


def biggest(pages, wanted):
    """picture id -> (largest webp on the server, alt text)"""
    out = {}
    for f in sorted(glob.glob(os.path.join(pages, "*.html"))):
        for p in BeautifulSoup(open(f, encoding="utf-8").read(), "html.parser").find_all("picture"):
            img = p.find("img")
            if not img:
                continue
            k = img.get("src", "").split("/")[-1].split(".")[0]
            if k not in wanted:
                continue
            for z in p.find_all("source"):
                for u, w in re.findall(r"(\S+) (\d+)w", z.get("srcset", "")):
                    if u.split("/")[-1].startswith(k + ".") and u.endswith(".webp") and int(w) > out.get(k, (0,))[0]:
                        out[k] = (int(w), u, img.get("alt") or out.get(k, (0, 0, ""))[2])
            if k in out and not out[k][2] and img.get("alt"):
                out[k] = (out[k][0], out[k][1], img["alt"])
    return out


def crop(im, ratio, cx, cy):
    W, H = im.size
    r = ratio[0] / ratio[1]
    w, h = (W, W / r) if W / r <= H else (H * r, H)
    x, y = min(max(cx * W - w / 2, 0), W - w), min(max(cy * H - h / 2, 0), H - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h)))


def main(pages, cache, out):
    spec = json.load(open(os.path.join(LIVE, "media.json"), encoding="utf-8"))["crops"]
    src = biggest(pages, {v["src"] for v in spec.values()})
    missing = {v["src"] for v in spec.values()} - set(src)
    if missing:
        raise SystemExit("not found on the live pages: %s" % missing)
    os.makedirs(cache, exist_ok=True)
    os.makedirs(os.path.join(out, "media"), exist_ok=True)

    def fetch(k):
        f = os.path.join(cache, k + ".webp")
        if not os.path.exists(f) or os.path.getsize(f) < 1000:
            subprocess.run(["curl", "-sfL", "-m", "40", "-o", f, SITE + src[k][1]], check=True)
        return k, Image.open(f).convert("RGB")
    with ThreadPoolExecutor(6) as ex:
        ims = dict(ex.map(fetch, src))

    index, jobs = {}, []
    for name, v in spec.items():
        im = crop(ims[v["src"]], v["ratio"], v["cx"], v["cy"])
        tag = hashlib.sha256(im.tobytes()).hexdigest()[:8]
        widths = [w for w in (WIDE if v["ratio"] == [16, 9] else TALL) if w < im.width * .9] + [im.width]
        if v.get("only") == "share":  # used for the share image alone
            index[name] = {"share_only": True}
            continue
        entry = {"w": im.width, "h": im.height, "alt": src[v["src"]][2], "avif": [], "webp": []}
        for w in widths:
            r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            for ext, kw in (("avif", {"quality": 62, "speed": 7}), ("webp", {"quality": 82, "method": 5})):
                path = "/media/%s.%s-%d.%s" % (name, tag, w, ext)
                entry[ext].append((path, w))
                jobs.append((r, path, kw))
        j = im if im.width <= 1280 else im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
        path = "/media/%s.%s.jpg" % (name, tag)
        entry["jpg"] = path
        jobs.append((j, path, {"quality": 82, "optimize": True, "progressive": True}))
        index[name] = entry

    def save(job):
        im, path, kw = job
        f = out + path
        if not os.path.exists(f):
            im.save(f, **kw)
    with ThreadPoolExecutor(os.cpu_count() or 4) as ex:
        list(ex.map(save, jobs))

    # share images: the wordmark band of the live /og/journal.jpg over this page's own picture
    og = os.path.join(cache, "og-journal.jpg")
    if not os.path.exists(og):
        subprocess.run(["curl", "-sfL", "-m", "40", "-o", og, SITE + "/og/journal.jpg"], check=True)
    band = Image.open(og).convert("RGB").crop((0, 0, 1200, 172))
    share = {}
    for name, e in index.items():
        if not name.endswith("16x9"):
            continue
        v = spec[name]
        im = crop(ims[v["src"]], [1200, 458], v["cx"], v["cy"]).resize((1200, 458), Image.LANCZOS)
        card = Image.new("RGB", (1200, 630)); card.paste(band, (0, 0)); card.paste(im, (0, 172))
        b = io.BytesIO(); card.save(b, "JPEG", quality=84, optimize=True, progressive=True)
        path = "/media/share-%s.%s.jpg" % (name.split("-")[0], hashlib.sha256(b.getvalue()).hexdigest()[:8])
        open(out + path, "wb").write(b.getvalue())
        share[name.split("-")[0]] = path
    json.dump({"pictures": {k: v for k, v in index.items() if "w" in v}, "share": share}, open(os.path.join(LIVE, "media-index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(index), "pictures,", len(share), "share images,", len(os.listdir(os.path.join(out, "media"))), "files,",
          sum(os.path.getsize(os.path.join(out, "media", f)) for f in os.listdir(os.path.join(out, "media"))) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
