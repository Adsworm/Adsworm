---
name: exhibit-reel
description: The faceless, voice-led Instagram reel where every sentence gets its own animated exhibit (slabs, cards, rolling numbers, stamps, a pointer that clicks), captions arrive word by word, and a progress axis runs under it all. One script.json drives voice, timing and picture. Use for news, "X can now do Y", data stories, how-it-works and tool walkthroughs when no face or footage is wanted, or when asked for a reel "like the distribb / kinetic infographic one".
---

# Exhibit reel

A reel with no face and no footage. A voice talks fast and plainly; for each sentence the screen shows one small animated exhibit that proves or pictures it; the caption follows the voice two to four words at a time. The frame's furniture never moves, so the eye always knows where to look.

Learned from one reel that was measured frame by frame: `references/reference-breakdown.md`. The method is reused; the look is Adsworm's (cream paper, navy ink, electric blue, gold).

Engine: `projects/exhibit-reel/` (Remotion). One engine, many reels: `reels/<slug>/script.json`.

## When to use it

| Job | Use |
|---|---|
| News, a new feature, a data story, how a tool works, a pro tip; no face wanted | **this skill** |
| Two people talking, a relatable mistake, Hinglish dialogue | `explainer-module` |
| A long landscape film with one camera over one board | `cinematic-film` |
| An ad with offer, price and end card | `remotion-ad-kit` |

## The frame (1080 x 1920)

| Zone | What sits there |
|---|---|
| 246 to 300 | rule, small-caps `label` of the beat, `PART 04` on the right |
| 330 to 1090 | the stage: the beat's exhibit (900 x 760) |
| 1150 to 1240 | the caption line |
| 1210 down | the beat number, enormous and nearly invisible |
| 1400 to 1470 | the axis: a dot per beat, a line that fills, flags on beats marked `flag`, the `source` line |
| 1540 down | empty (Instagram's caption and buttons) |

## The script

Write for the ear first. One beat is one sentence and one exhibit.

| Part | Beats | Job |
|---|---|---|
| Claim | 1 to 2 | the result or the question, with a number on screen inside 2 seconds |
| Why it matters | 2 to 3 | a proof someone else gave, or your own data with its source |
| The turn | 1 to 2 | the easy answer, then why it is wrong |
| How | 2 to 3 | what to do, as verbs |
| Pro tip | 1 | one step with a number in it |
| Payoff | 1 | what they get, plainly |
| Save and send | 1 | "send it to a friend who ..." names a person they know |
| Keyword | 1 | "Comment WORD and I'll send you ..." and the thing must exist |

- **Length:** 10 to 14 beats, 140 to 165 spoken words, 45 to 52 seconds. The voice starts at 0.0 s.
- **Pace:** 180 to 195 words a minute (Kokoro `speed` 1.15). The reference runs at 221; a business owner hearing it once does not keep up.
- **Each beat on screen 2 to 7 seconds.** Under 1.6 s `voice.py` warns: an exhibit cannot land in less.
- **Facts first.** The rules of `reel-pipeline` stand: every number has a source, an independent check before any voice, `audience-panel` when the reel teaches. No client or account names.
- **Real numbers carry their source** in `source` (the line under the axis). Anything drawn for illustration says so on the exhibit (`note`).

## script.json

```json
{
  "title": "The Diwali Spike", "keyword": "SPIKE", "counter": "PART", "theme": "paper",
  "voice": {"engine": "kokoro", "name": "am_michael", "speed": 1.15},
  "source": "18 Meta ad accounts, blended · read 12 Nov 2026",
  "stack": ["Cost per enquiry", "18 ad accounts", "Check two numbers"],
  "beats": [
    {"id": "b3", "label": "September to Diwali week", "flag": true,
     "say": "One enquiry went from ₹147 in September to ₹210 in Diwali week.",
     "tts": "One enquiry went from one forty-seven rupees in September, to two hundred and ten in Diwali week.",
     "hi": {"₹147": "ink", "₹210": "accent"}, "tags": {"Diwali": "2026"},
     "exhibit": {"type": "kpis", "tiles": [{"label": "September", "value": 147, "prefix": "₹", "at": "₹147"}]}}
  ]
}
```

| Field | Meaning |
|---|---|
| `say` | the caption, one token per spoken word or number. Punctuation ends a caption phrase |
| `tts` | how the voice reads it, when that differs ("₹147" is said "one forty-seven rupees") |
| `hi` | caption words that get a filled box: `ink`, `accent`, `gold`. One or two per beat |
| `tags` | a tiny chip after a caption word ("2026", "DM") |
| `label` | the header line for this beat: say what the exhibit is, not what the voice says |
| `wipe` | the title-stack whip covers the cut into this beat. Use it at chapter breaks, 2 to 4 per reel |
| `flag` | plants a flag on the axis: the beats that carry the argument |
| `stack` | the short titles on the wipe's slabs |
| `theme` | `paper` (default) or `night` (navy ground) |
| `at`, `...At` | a word of this beat's `say`: the thing appears when it is spoken. `"cost#2"` is the second "cost". A number is a frame offset from the beat's start |

## Exhibits

| `type` | Shows | Props |
|---|---|---|
| `bars` | slabs growing from the left edge, a number rolling at each end | `rows: [{label, value, tone?, at?, from?, shrinkTo?, shrinkAt?}]`, `prefix`, `suffix`, `max`, `values: false`, `note`, `noteAt` |
| `tiles` | "this many": a counter, a grid of cards, chips that split the total | `count`, `label`, `groups: [{n, label, tone}]`, `at`, `cols` |
| `kpis` | two or three numbers side by side; a loop marks one | `tiles: [{label, value, from?, prefix?, suffix?, decimals?, tone?, sub?, at?}]`, `loop`, `loopAt`, `foot`, `footAt`, `kicker` |
| `versus` | the assumption, small and grey and struck out, against the finding, large | `a: {kicker, text}`, `b: {kicker, text, tone?}`, `strikeAt`, `bAt`, `stamp`, `stampAt` |
| `doc` | a record, a quote or a note on a tilted sheet; one row marked; a stamp | `title`, `sub`, `rows: [[key, value]]`, `hiRow`, `hiAt`, `stamp`, `stampAt`, `stampTone`, `stampX` |
| `slope` | two points in time, one line per measure, only real end values | `left`, `right`, `series: [{name, from, to, tone, label, at?}]`, `foot` |
| `typing` | a form filling itself in | `chip`, `fields: [{label, text, at}]` |
| `checks` | steps or a short list, each ticking on its cue | `items: [{text, at}]`, `chip` |
| `save` | a bookmark that fills, a paper plane that leaves, a friend's line | `saveAt`, `sendAt`, `quote`, `quoteAt` |
| `comment` | proof cards, a big button with the keyword, the word typed and sent | `keyword`, `promise`, `cards: [{kicker, big}]`, `typeAt`, `sendAt` |

Tones: `ink`, `accent` (blue), `gold`, `steel`, `bright`.

**A new exhibit** is one function in `src/exhibits.tsx`, added to `EXHIBITS`. It gets `f` (frames since the beat began), `at(word)` and the props, and is built from the parts in `src/kit.tsx`: `Pop`, `Card`, `Slab`, `Chip`, `Kicker`, `Stamp`, `Roll`, `Typed`, `Cursor`, `Flag`, `Loop`, `Confetti`. A part that appears plays its own sound.

## Build

```bash
cd projects/exhibit-reel && npm ci && bash scripts/setup_voice.sh          # once per machine
export REMOTION_BROWSER_EXECUTABLE=$(find /opt/pw-browsers -name chrome-headless-shell -path '*linux64*' | head -1)   # cloud sessions: the preinstalled browser
REEL=<slug> ~/.venvs/voice/bin/python scripts/voice.py                     # voice + word timings; prints CHECK lines
REEL=<slug> STILLS=61,140,331 node scripts/render.mjs --no-voice           # stills for layout checks (SAFE=1 shows Instagram's zones)
REEL=<slug> COVER_FRAME=61 node scripts/render.mjs                         # out/ADSWORM_<slug>_9x16.mp4 and its cover
```

`voice.py` writes `public/voice.wav` and `src/timeline.json`. Both belong to the last reel built; re-run it when switching reels or after any script change. The render masters to -14 LUFS with a limiter.

**Voice routes.** `kokoro` is free and runs on the machine (Apache-2.0 model, English). `{"engine": "file", "src": "voice.mp3"}` takes a finished take in the reel folder (Higgsfield, a person): the words are found in it and the beats cut themselves.

## Rules that make it work

1. **One exhibit per sentence.** If a sentence has no picture, cut the sentence.
2. **Something lands on the stressed word.** Give every exhibit at least one `at` on the word that matters, not on the beat's start.
3. **The stage is never empty.** An exhibit's frame (its cards, blanks, first bar) is there within a few frames of the cut; the cue only fills it in. A blank stage for a second reads as a glitch.
4. **A number on screen inside 2 seconds**, and one in at least half the beats.
5. **Captions are 2 to 4 words.** Box the word that carries the line; never box more than two.
6. **The label names the exhibit** ("What 18 accounts showed"), so a muted viewer can follow from labels and captions alone.
7. **The last two beats are always `save` then `comment`.** The keyword is one short word in capitals.
8. **Hard cuts.** Wipes only at chapter breaks.

## Check before delivery

- `voice.py` printed no `CHECK:` line, and every beat matched its words.
- One still per beat, looked at: nothing cut by the stage's right edge, no exhibit running into the caption line, every `at` thing visible by the end of its beat.
- Two frames a second of the finished file, looked at as a sheet: no beat opens on an empty stage, numbers land before their beat ends, every wipe covers its cut.
- The first frame after 2 seconds already shows the hook's number.
- `meta-delivery-qa` `check_specs.sh` passes; loudness is -14 LUFS.
- I cannot hear the voice: the owner listens once before posting.

## Limits

- No music bed is shipped. Sound is the voice plus the parts' own effects.
- English only for now. The word timing uses an English speech recogniser, so a Hinglish take will not line up. Hinglish needs the forced aligner from `explainer-module` wired into `voice.py` first.
- No format makes a reel go viral. This one holds attention by changing the picture every sentence; the topic and the first line still decide.
