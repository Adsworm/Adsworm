#!/usr/bin/env python3
"""Open a cited source and show the words around a pattern, for evidence checks.

Usage: python3 -I fetch_source.py <url> [regex ...]
The page text is cached in a temporary folder. PDFs are read with pdftotext.
Each regex prints up to three matches with 200 characters either side.
"""
import hashlib, html, os, re, subprocess, sys, tempfile

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
CACHE = os.path.join(tempfile.gettempdir(), "source-cache")


def get(url):
    os.makedirs(CACHE, exist_ok=True)
    h = hashlib.md5(url.encode()).hexdigest()[:10]
    raw, txt = os.path.join(CACHE, h + ".raw"), os.path.join(CACHE, h + ".txt")
    if not os.path.exists(txt):
        r = subprocess.run(["curl", "-sL", "-m", "45", "-A", UA, "-H", "Accept: text/html,application/xhtml+xml",
                            "-o", raw, "-w", "%{http_code} %{content_type}", url], capture_output=True, text=True)
        data = open(raw, "rb").read() if os.path.exists(raw) else b""
        if data[:4] == b"%PDF":
            subprocess.run(["pdftotext", "-layout", raw, txt + ".p"])
            t = open(txt + ".p", errors="ignore").read() if os.path.exists(txt + ".p") else ""
        else:
            s = data.decode("utf-8", "ignore")
            s = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", s, flags=re.S)
            t = html.unescape(re.sub(r"<[^>]+>", " ", s))
        t = re.sub(r"[ \t\r\f\v]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n", t)
        open(txt, "w").write(r.stdout + "\n" + t)
    return open(txt, errors="ignore").read()


if __name__ == "__main__":
    text = get(sys.argv[1])
    print(text.split("\n")[0], "|", len(text), "characters")
    for pat in sys.argv[2:]:
        hits = list(re.finditer(pat, text, re.I))
        if not hits:
            print("  [%s] NOT FOUND" % pat)
        for m in hits[:3]:
            print(("  [%s] …%s…" % (pat, text[max(0, m.start() - 200):m.end() + 200])).replace("\n", " "))
