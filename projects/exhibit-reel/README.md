# Exhibit reel engine

The faceless, voice-led reel: one animated exhibit per sentence, captions word by word, a progress axis underneath. How to write and build one: `plugins/motion-studio/skills/exhibit-reel/SKILL.md`.

| Path | What it is |
|---|---|
| `reels/<slug>/script.json` | the whole reel: voice, beats, captions, exhibits |
| `scripts/voice.py` | script → `public/voice.wav` + `src/timeline.json` (the frame of every word) |
| `scripts/render.mjs` | stills for checks, or the finished reel mastered to -14 LUFS |
| `scripts/setup_voice.sh` | one-time: the free voice and the word-timing recogniser |
| `src/frame.tsx` | the furniture: paper, header, ghost number, captions, axis, the wipe |
| `src/exhibits.tsx` | the ten exhibits |
| `src/kit.tsx` | the parts exhibits are made of |
| `src/theme.ts` | Adsworm colours in two skins, and the layout zones |

Reels: `diwali-spike` (49 s, English; the same approved facts as `projects/films/diwali-spike/`).

Remotion needs a Company Licence for organisations of four or more people: https://remotion.pro
