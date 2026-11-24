"""reels/<slug>/script.json -> public/voice.wav + src/timeline.json (the script plus the frame of every word).

    REEL=<slug> ~/.venvs/voice/bin/python scripts/voice.py

Two voice routes, set by "voice" in script.json:
  {"engine": "kokoro", "name": "am_michael", "speed": 1.15}   free, runs here (Apache-2.0 model); one clip per beat
  {"engine": "file", "src": "voice.mp3"}                        a finished take in the reel folder (Higgsfield,
                                                                a person); beats are found from the words

Each beat has `say` (what the caption shows, one token per spoken word or number) and optionally `tts` (how the
voice should read it: "one forty-seven rupees" for "₹147"). Word times come from a speech recogniser run on the
audio and matched to `say`; a caption token the recogniser wrote differently takes the time between its neighbours.
"""
import difflib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "reels" / os.environ["REEL"]
FPS = 30
SR = 24000


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def heard(model, audio, sr):
    """[(word, start, end)] from the recogniser."""
    a16 = resample_poly(audio, 16000, sr).astype(np.float32)
    segs, _ = model.transcribe(a16, language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words]


def align(tokens, words, dur):
    """One (start, end) per caption token. Matched tokens take the recogniser's time; runs it wrote differently
    (numbers, names) share the gap between their neighbours by length."""
    sm = difflib.SequenceMatcher(a=[norm(t) for t in tokens], b=[norm(w[0]) for w in words], autojunk=False)
    times = [None] * len(tokens)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (words[blk.b + k][1], words[blk.b + k][2])
    matched = sum(t is not None for t in times)
    i = 0
    while i < len(tokens):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(tokens) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i else (words[0][1] if words else 0.0)
        t1 = times[j][0] if j < len(tokens) else (words[-1][2] if words else dur)
        t1 = max(t1, t0)
        lens = [max(2, len(norm(tokens[k]))) for k in range(i, j)]
        c = t0
        for k, n in zip(range(i, j), lens):
            d = (t1 - t0) * n / sum(lens)
            times[k] = (c, c + d)
            c += d
        i = j
    return times, matched


def trim(a, sr, floor=0.012, keep=0.03):
    loud = np.flatnonzero(np.abs(a) > floor)
    if not len(loud):
        return a
    return a[max(0, loud[0] - int(keep * sr)) : min(len(a), loud[-1] + int(keep * 2 * sr))]


def cue_words(node):
    """Every word an exhibit is timed to: string values of keys named `at` or ending in `At`."""
    if isinstance(node, dict):
        for k, v in node.items():
            if (k == "at" or k.endswith("At")) and isinstance(v, str):
                yield v
            else:
                yield from cue_words(v)
    elif isinstance(node, list):
        for v in node:
            yield from cue_words(v)


def main():
    from faster_whisper import WhisperModel

    s = json.loads((DIR / "script.json").read_text())
    v = s.get("voice", {})
    pause, lead, tail = s.get("pause", 0.16), s.get("lead", 0.1), s.get("tail", 1.1)
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    beats, parts, cursor, lines = [], [np.zeros(int(lead * SR), np.float32)], lead, []

    if v.get("engine", "kokoro") == "file":
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(DIR / v["src"]), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        audio = np.frombuffer(raw, np.float32)
        tokens = [t for b in s["beats"] for t in b["say"].split()]
        times, matched = align(tokens, heard(asr, audio, SR), len(audio) / SR)
        parts, k = [audio], 0
        for b in s["beats"]:
            n = len(b["say"].split())
            beats.append((b, times[k : k + n], 0.0))
            k += n
        cursor = len(audio) / SR
        lines.append(f"file {v['src']}: {matched}/{len(tokens)} words matched")
    else:
        from kokoro_onnx import Kokoro

        home = Path(os.environ.get("KOKORO_HOME", Path.home() / "models/kokoro"))
        tts = Kokoro(str(home / "kokoro-v1.0.onnx"), str(home / "voices-v1.0.bin"))
        name, speed = v.get("name", "am_michael"), v.get("speed", 1.15)
        for b in s["beats"]:
            a, sr = tts.create(b.get("tts") or b["say"], voice=name, speed=b.get("speed", speed), lang="en-gb" if name[0] == "b" else "en-us")
            a = trim(a.astype(np.float32), sr)
            tokens = b["say"].split()
            times, matched = align(tokens, heard(asr, a, sr), len(a) / sr)
            beats.append((b, times, cursor))
            lines.append(f"{b['id']:>4}  {len(a) / sr:4.1f}s  {matched}/{len(tokens)} words matched")
            gap = b.get("pause", pause)
            parts += [a, np.zeros(int(gap * sr), np.float32)]
            cursor += len(a) / sr + gap

    total = cursor + tail
    out_beats, problems = [], []
    for i, (b, times, start) in enumerate(beats):
        first = start + times[0][0]
        cut = 0 if i == 0 else round(max(0.0, first - 0.07) * FPS)
        words = [{"w": t, "f": round((start + a) * FPS), "t": round((start + e) * FPS)} for t, (a, e) in zip(b["say"].split(), times)]
        have = {norm(w["w"]) for w in words}
        for c in cue_words(b.get("exhibit", {})):
            if norm(c.split("#")[0]) not in have:
                problems.append(f"{b['id']}: cue word {c!r} is not in the beat's `say`")
        out_beats.append({**{k: x for k, x in b.items() if k not in ("tts", "pause", "speed")}, "from": cut, "words": words})
    for i, b in enumerate(out_beats):
        b["to"] = out_beats[i + 1]["from"] if i + 1 < len(out_beats) else round(total * FPS)
        if (b["to"] - b["from"]) / FPS < 1.6:
            problems.append(f"{b['id']}: only {(b['to'] - b['from']) / FPS:.1f}s on screen; an exhibit needs about 2s")

    audio = np.concatenate(parts + [np.zeros(int(tail * SR), np.float32)])
    sf.write(ROOT / "public" / "voice.wav", resample_poly(audio, 2, 1).astype(np.float32), SR * 2, subtype="PCM_16")
    tl = {"fps": FPS, "frames": round(total * FPS), **{k: s[k] for k in ("title", "counter", "theme", "source", "stack", "keyword") if k in s}, "beats": out_beats}
    tl.setdefault("counter", "PART")
    tl.setdefault("theme", "paper")
    (ROOT / "src" / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))

    n_words = sum(len((b.get("tts") or b["say"]).split()) for b in s["beats"])
    print("\n".join(lines))
    print(f"{len(out_beats)} beats · {n_words} spoken words · {total:.1f}s · {n_words / (cursor - lead) * 60:.0f} words a minute")
    for p in problems:
        print("CHECK:", p)
    if problems and "--strict" in sys.argv:
        sys.exit(1)


if __name__ == "__main__":
    main()
