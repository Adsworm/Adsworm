# Adsworm × Claude — working context (load this instead of re-reading old chats)

Updated 22 Oct 2026. Branch: `claude/funny-goldberg-b6mbmv`.

## Who / what
- **Adsworm** (adsworm.com), Delhi NCR performance agency. Founder **Aman Rai**, IG **@amanrai.official** (3.6K followers, 110 posts) + **@adsworm**.
- Brand: navy-black #080C14, cream #F0EEE8, blue #1B5EF7/#2B7BFF, gold #C8A96E · Bebas Neue + DM Sans · `brands/adsworm/brand.json`, verified claims in `brands/adsworm/claims.md` (280+ brands, since 2020, India/UK/UAE; never guarantee ROAS).
- Owner prefs: direct, premium, Hinglish chat OK. **Reels now in ENGLISH** (international audience). Token-frugal: cheap models for agents, short reports.

## What the data says (@amanrai.official, last 12 posts)
- AI-tool news reels win: "Video editing is about to change forever" 55K views/2.1K likes, "viral animated content…" 48K/1.4K.
- Meta-ads / clinic tips reels: 60–700 views. → Lead with AI/creative-tech news, use the agency lens (ad spend, CPA) as the differentiator.
- His face: thick full beard, voluminous swept-up dark hair, warm brown skin, **no glasses**, olive/earth hoodies & jackets. Refs: `/tmp/claude-0/face/pfp.jpg`, `p02.jpg` (Higgsfield media ids 1d907517…, 16fd5905…).

## Built so far
- `plugins/motion-studio/` Claude Code plugin (9 skills incl. `explainer-module`), `install.sh`, `docs/RESEARCH.md`.
- Reels: 01 (kinetic type, rejected: generic), 02 (dark cinematic, rejected: weird, unsynced), **03** `projects/adsworm-reel-03` (Hinglish two-avatar explainer, Diwali/Meta updates, 59 s, PASS). Feedback on 03: wants English, next-level motion, face-matched avatar, fluent voice, more original format.
- **04** `projects/adsworm-reel-04` = engine v2 pilot (English, flying camera over one canvas, THE ALGORITHM orb, face-matched Aman, synced captions, synth SFX), 39.5 s, spec PASS. Voice: one ElevenLabs v4 dialogue call (Aman = Holden 3c9d6053…, ALGO = Anika 4b2dc8f3… chosen for Indian-English accent — owner asked the female voice to sound Indian), silences capped 0.2 s + 1.06× tempo in `scripts/voice.py`. Owner verdict on 04: "bahut bekar, samajh nahi aaya" — too abstract (orb, flying camera, glitch, jargon). Do NOT reuse that format.
- **05** `projects/adsworm-reel-05` = reel 03's format in plain English: receipts card + Aman (3D) & Riya the brand owner (3D, Indian-English voice Anika) asking the client's questions. One-pass dialogue voice. 50.4 s, PASS. Rule going forward: clarity first — one idea per card, plain words, the second character asks what a client would ask.
- Pipeline (reel 03): `script/script.json` → `scripts/voice.py` (TTS + word timings → `timeline.json`, cache keyed by text hash, live `{days}` countdown, `--variant paid`) → Remotion (`src/reel/*`) → `scripts/render-reel.mjs` (−14 LUFS) → `check_specs.sh`.
- Render env: `REMOTION_BROWSER_EXECUTABLE=/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell`; run node scripts via `bash -c 'cd <project> && …'`.

## Voice findings (22 Oct)
- Choppy cause: per-line TTS calls + rate +40% + Hinglish code-switching + silence trim.
- **ElevenLabs v4 via Higgsfield** (`generate_audio`, model `elevenlabs_v4`, `dialogue:[{text,voice_type,voice_id}]`): whole conversation in ONE call, ~0.9 credits / 200 chars (~5 credits per reel). Word timings via faster-whisper `small` (word_timestamps). Presets tried: Holden (male) 3c9d6053…, Isla (female) 7367e919….
- Free fallback: edge-tts `en-US-AndrewMultilingualNeural` / `BrianMultilingualNeural` at +8%, whole paragraph per call.
- Best: clone Aman's own voice (Higgsfield `create_voice` widget, 1–2 min clean speech) → his voice in every reel.

## Motion upgrades to use (Remotion)
- Virtual camera over one infinite canvas (CSS 3D `perspective`, zoom/pan between "rooms"), `@remotion/motion-blur` CameraMotionBlur, `@remotion/paths` interpolatePaths morphs, rebuilt UI in React instead of flat screenshots, animated counters, depth parallax.

## Higgsfield
- ~1,100 credits. nano_banana_pro character sheets ~2 credits each; avatars keyed with `scripts/avatars.py` (green bg).

## Rules
- Facts only with receipts in `script/sources.md`. Ad spend / campaign activation only on owner's explicit go (create paused).
- Commit trailers: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` + `Claude-Session: https://claude.ai/code/session_01NzyjL8BD95hveymJMb1FZJ`.

## Content pipeline (22 Oct 2026, owner-requested)
Research agent → concept/script agent → approval agent (facts+strategy) → production director (retention, delivery, sound) → build. Files per day in `docs/pipeline/<date>/` (01-research, 02-concepts, 03-approval, 04-director, reel-*.final.json, POSTING.md).
Engine = `projects/adsworm-reel-06` (data-driven: sections[].views in script.json, item types in `src/reel/views.tsx`; copy the project per reel, drop final JSON in `script/script.json`, generate the dialogue in ONE ElevenLabs v4 call → `script/dialogue.mp3`, `python3 scripts/voice.py`, `node scripts/render-reel.mjs --no-voice`).
22 Oct output (agency @adsworm): reel-06 "Ads feel expensive this October" (OCTOBER), reel-07 "Meta product browsing from 28 Oct" (BROWSE).

## Engine v3 (22 Oct, after owner feedback "no fun / conversation not clear")
`projects/adsworm-reel-08` (reel A) / `-09` (reel B). Learned from reference reel Det2rTBzoEq (`docs/playbook/REFERENCE-Det2rTBzoEq.md`) + research playbook (`docs/playbook/REEL-PLAYBOOK.md`):
teacher (Aman) + student who gets it wrong (Riya) as talking-head busts with lip-flap (`public/faces/*`, built by `scripts/faces.py` from AI-edited mouth frames), karaoke bubble captions (2–4 words), proof board that builds on spoken words (`views` with `word`, new items in `src/reel/board.tsx`), stickers, whip transitions, zoom-punch hook + thump, follow/share ending + wink.
Voice: ElevenLabs v4 dialogue with inline audio tags (`tags` per line; Higgsfield passes them through); `voice.py` keeps non-silent gaps (laughs). `python3 scripts/dialogue.py` prints the generate_audio params.

## Engine v4 + batch of 11 Nov 2026 (current: start here)
- **Engine:** `projects/adsworm-reel-10` = one engine, many reels (`reels/<slug>/script.json + dialogue.mp3 + sources.md`, `REEL=<slug>` on every script). Adds: listener reactions and pre-line faces (`react`, `pre`; frames aman `laugh surprised wink`, riya `shock laugh doubt worry`), sound played by visuals (`Sfx.tsx`, numpy-synthesized `public/sfx`), open-loop chip + payoff breath (`loop`, `payoff`), finished frame 0, pad ducking, generic board items (`headline scene chatThread aiChat clock plan`), free edge-tts draft (`draft_voice.py`), `qa_report.py`.
- **Skills:** `plugins/motion-studio` 1.1.0: `explainer-module` (v4 + `references/retention-rules.md`, `script-schema.md`), new `reel-pipeline`. Rulebook: `docs/playbook/EDITING-PSYCHOLOGY.md`.
- **Process that worked:** research agent → I write the scripts → independent approval agent (facts + edit) → free draft QA → paid voice (one call per reel, ~3.5 credits) → render. Never generate voice before approval.
- **Batch** (`docs/pipeline/2026-11-11/`, kit in `POSTING.md`): `black-friday-week` (FRIDAY, post by Sun 15 Nov), `chatgpt-ads` (CHATGPT), `late-replies` (REPLY). Next candidates from the research: "Stop touching your ads every day" (pressure-cooker analogy, Meta's 50-conversions receipt), "Boost is not a campaign", "Meta counts more sales from 12 Nov".
- If the worker restarts mid-call, check Higgsfield `transactions` before re-sending a paid generation.

## Hinglish reel + first-party data (12 Nov 2026)
- **Reel:** `reels/october-bleed` (Hinglish, keyword SETUP), files in `docs/pipeline/2026-11-12/` (`01-research.md`, `02-account-data.md`, `POSTING.md`). Owner's brief: "October bled, after Diwali performance is coming back; explain why, what Meta changed, how to structure".
- **What our accounts actually showed (18 accounts, anonymised, read-only pull):** cost per message enquiry rose Sep → Oct in 15 of 17 (median +16%), but CPM and cost per click did NOT rise (about −5%). Diwali week (1–8 Nov) was the peak (₹210 blended vs ₹147 Sep, ₹165 Oct); 9–11 Nov fell back to ₹164. So: say "enquiry mehngi" and "cost peak se neeche aayi hai" (13 of 16 accounts, three days); never "CPM went up", "back to normal" or "better than October". The independent approval pass (`03-approval.md`) caught a green "wapas ✓" stamp that implied recovery. Client names and account ids stay out of the repo.
- **Hinglish engine rules:** `"lang": "hi"`; `say` in Devanagari + English, `show` in Latin with the same word count per line; cues written against the Latin caption; Whisper `medium`, one pass on the raw audio, sound-skeleton alignment (`voice.py`). New board items `columns`, `formula`, actor `disc`. Details in `plugins/motion-studio/skills/explainer-module/references/script-schema.md`.
- **Voice:** same presets as the English reels (Holden, Anika) read Devanagari clearly: 128 of 130 words matched by Whisper. ElevenLabs Hindi came out slow (2.07 words/s), so `tempo` is 1.15; 130 words ran 56 s. Aim for ~120 words next time. Accent by ear is still unverified.
- **Gotcha:** `timeline.json` is built by `voice.py` from `script.json`; re-run it after any view change or the render shows the old board.

## Andromeda batch (13 Nov 2026)
- **Reels:** `reels/andromeda-2` (keyword ANDROMEDA, 50 s) and `reels/ad-is-targeting` (keyword TARGET, 53 s), both Hinglish. Files in `docs/pipeline/2026-11-13/` (`01-research.md`, `03-approval.md`, `POSTING.md` with the order for all six reels).
- **Findings to keep:** "Andromeda 2.0" is not a Meta name (Meta's 28 Oct 2026 post says "the next generation of Meta Andromeda"; "2.0" appears zero times). Meta: "no setting to switch on, no new campaign type to adopt, no migration to plan". No Meta page gives a number of ads; "one ad set", "30 ads" and "3 ads = 3 kinds of people" (from the owner's reference reel, @gabritataranni) have no Meta source. Any number of ads we say is "humari salaah".
- **Engine:** `src/reel/board3.tsx` adds `oldNew` (campaign structure old → new), `find` (find-in-page proof card), `truths` (true vs rumour save card). Headlines shrink with their longest line: keep each line ≤ 14 characters and use three lines instead.
- **Timing robustness (found on a draft):** in one pass Whisper skipped four whole lines, and `tighten` then cut the last line off. Now `voice.py` transcribes in ~18 s pieces, keeps audio up to the last loud sample, and writes the match rate; `qa_report.py` fails under 90% and walks every `…Word` / `…At` cue of any item.
- **Hook pattern that the research supports:** keep the scare word in line 1 ("Andromeda 2.0 aa gaya!") and pay it off with relief and a receipt. Calm myth-busting titles got hundreds of views; alarm titles got tens of thousands.

## Hinglish reels rejected; comprehension loop, exact captions, voice route (13 Nov 2026, later the same day)
- **Owner's verdict on october-bleed, andromeda-2 and ad-is-targeting: "samajh nahi aa raha."** Words not matching the voice, the female voice, Hindi ↔ English switches, the mannequin analogy, the concept. Do not post those three. Do not reuse: two-person Hinglish skits with clipped lines, Higgsfield preset voices for Hindi, analogies that need decoding, tempo above 1.0.
- **New gate before any voice: `motion-studio:audience-panel`.** A fresh judge agent plays eight viewer types (10,000 viewers), hears the script once; a rewriter fixes; a new judge re-hears; pass at 85. Full record and the passing script: `docs/pipeline/2026-11-13/05-comprehension-loop.md`. Reel: `reels/andromeda-plain` (one narrator, 119 words, literal pictures in `src/reel/board4.tsx`, key message in Devanagari).
- **Captions:** timings now come from the voice engine (`<audio>.words.json`, one entry per script word; `draft_voice.py` writes it). Whisper-based timing was off by 126 ms on average. Prefer a voice engine that returns word or character times.
- **Voice:** Higgsfield presets have no native Hindi male voice (114 listed). Options in `04-tools.md`: Sarvam Bulbul (Hinglish voices, about ₹2 a reel, no timestamps), ElevenLabs direct API with a Hindi library voice and `with-timestamps`, Azure hi-IN (word boundaries), or the owner's own cloned voice. edge-tts is for drafts only: its output may not be published. **Waiting on the owner: an API key or a one-minute recording of his voice.**
- **Fonts:** Teko and Mukta registered for the Devanagari range. A second face under the same family must have the identical weight range, or Latin text falls back to a serif.
- **Owner's decision (13 Nov, after the review draft): "Higgsfield hi use kro."** No Sarvam, no other voice service. Inside Higgsfield: all preset previews are English speakers (checked by language detection; Anika is the only accented one), so the levers are (1) send the voice text all in Devanagari (`tts` field per line, same word count as `say`; `dialogue.py` uses it and voices whole sentences as one turn), (2) test a few male presets on two lines and pick by transcript fidelity plus the owner's ear, (3) clone the owner's own voice with Higgsfield `create_voice` if he sends a one-minute recording. Higgsfield returns no word times, so captions need the forced aligner (`scripts/align_ctc.py`, being built; permissive Hindi CTC model only).
- **At the time of writing the Higgsfield connector was failing to connect (502) in the session**, so no final voice exists yet for `andromeda-plain`. Everything else is ready: `REEL=andromeda-plain python3 scripts/dialogue.py` prints the call.
- **Owner on the plain solo draft: "wahiyat; pehle wala hi better tha. Pehle wala use karo, par kahan kaise bolna hai wo dekho."** And: free only (no API keys, no new accounts, no recordings asked for again). So the target is `reels/andromeda-talk`: Aman + Riya talking, the Higgsfield voices (Holden, Anika), plain wording, with a per-line voice direction (`how` field; sheet in `docs/pipeline/2026-11-13/06-delivery-sheet.md`). Panel on it: understanding 90 PASS, enjoyment 70. Lesson: a script tuned only for comprehension came out flat; keep the two-person energy and test for understanding inside it.
- **Captions for Higgsfield audio:** `scripts/align_ctc.py` (forced alignment, MIT Hindi wav2vec2 model; install with `bash scripts/setup_align.sh`, about 1.6 GB, lost when the container is reclaimed). Measured 23 ms average start error against 126 ms for Whisper stamps. `voice.py` runs it automatically for `lang: hi` when the audio has no engine times, and keeps the result as `<audio>.ctc.json`.
- **Still open:** the voice for `andromeda-talk`. The Higgsfield connector was down (502) for the whole afternoon of 13 Nov. When it is back: `REEL=andromeda-talk python3 scripts/dialogue.py` → one `generate_audio` call (elevenlabs_v4) → save as `reels/andromeda-talk/dialogue.mp3` → `voice.py` → `qa_report.py` → render → send. Do not post october-bleed, andromeda-2 or ad-is-targeting as they are.
- **`andromeda-talk` delivered (13 Nov, evening).** Higgsfield came back; voice made with elevenlabs_v4 (Holden + Anika), text all in Devanagari, proven mood tags only (an unknown tag can be read aloud). First take discarded: "छाँटती" was heard as "चाटती" and "background" slurred; wording changed to "chunti hai" and "rang". Always run `scripts/heard.py` on a new take and replace any word that comes back wrong. Captions by `align_ctc.py`. The render script now ends with a limiter (true peak was −0.5 dBTP without it). Kit: `docs/pipeline/2026-11-13/POSTING-andromeda-talk.md`. Waiting for the owner's verdict on the voice and the delivery.

## cinematic-film skill added (18 Nov 2026)
- **What:** the owner sent a reel about "Cinematic Skill" (github.com/Moh4696/cinematic-skill, MIT, by exploraX). It makes narrated documentary-style films in code: Skia in Python, one camera over a board of photos, documents, cards, maps and numbers.
- **Where:** a pinned, reviewed copy lives at `plugins/motion-studio/skills/cinematic-film/` (commit `bf435561`, see `VENDORED.md` there). It loads as `motion-studio:cinematic-film`. The plugin is now v1.2.0.
- **Verdict:** a second format for case-study films, founder and brand stories and long-form; not a replacement for the reel engine and not a fix for the Hindi voice. Landscape first: 9:16 renders but the scene must be written for vertical, and its burned captions sit where Instagram's interface is.
- **Setup:** system libraries plus a Python environment at `~/.venvs/cinematic`; the commands are in the skill's "Adsworm notes". Lost when the container is reclaimed.

## First film: "The Diwali Spike" (20 Nov 2026)
- **Owner said "banao" without naming a client**, so the film uses the anonymised 18-account Diwali data (`docs/pipeline/2026-11-12/02-account-data.md`). Project: `projects/films/diwali-spike/` (its `README.md` lists sources, limits and checks). English narration, 1:31, 1920x1080, landscape.
- **Independent fact and clarity check: approve with fixes, all applied.** Largest: the close must say "this October", not "this Diwali" (no Diwali-week click cost was measured; after Diwali cost per click was 17.5% above October).
- **Voice: Higgsfield had 0.45 credits; the narration needs about 5.5.** The film uses Kokoro `am_michael` (open-source, Apache-2.0, free, runs locally). All script words were heard correctly in a transcript check. The owner has not yet judged this voice. Swapping to the Higgsfield voice after a top-up is one re-voice; the scene re-times itself.
- **Tools kept:** `projects/films/tools/kokoro_takes.py`, `projects/films/tools/heard_en.py`. Kokoro also ships Hindi voices (`hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi`); untested here.

## Exhibit reel: a new format learned from a reference (24 Nov 2026)
- **Owner sent instagram.com/reel/DfZ6ypijJW- (distribb.io) and asked to learn that kind of edit and update the skills.** It is a faceless, fully coded reel: one animated exhibit per sentence, captions word by word, a progress axis. Measured: 46.4 s, 166 words, 221 words a minute, 14 numbered parts, 7 wipes. Breakdown: `plugins/motion-studio/skills/exhibit-reel/references/reference-breakdown.md`.
- **New engine:** `projects/exhibit-reel/` (Remotion). One `reels/<slug>/script.json` drives voice, word timing and picture. Ten exhibits: bars, tiles, kpis, versus, doc, slope, typing, checks, save, comment. Adsworm colours on cream paper (`theme: "night"` for the navy ground).
- **New skill:** `motion-studio:exhibit-reel`; `motion-director` routes faceless reels to it. Plugin is v1.3.0.
- **Voice:** Kokoro (free, local) by default through `scripts/voice.py`, which also times every caption word with a speech recogniser; `{"engine": "file"}` takes a finished take. English only for now. `bash scripts/setup_voice.sh` makes `~/.venvs/voice` and fetches the model files to `~/models/kokoro/` (lost when the container is reclaimed).
- **Sample:** `reels/diwali-spike` (49.5 s, keyword SPIKE), the same approved facts as the Diwali film, with sources and a posting kit in the reel folder. The owner has not yet judged it.
- **Lessons:** a beat that opens on an empty stage reads as a glitch (frames first, events on the cue); exhibits must fill the 900 x 760 stage or the frame looks thin; check two frames a second of the finished file, not only stills.
