# Journal reconciliation and the ten-treatment plan

Checked against the live site on 13 and 14 December 2026. This replaces the publishing notes in the first version of `articles/README.md`.

## 1. What is live today (verified)

- 53 URLs in the sitemap, 13 of them journal articles. Unchanged from the November audit in `04-website-seo-audit.md`.
- The site is a static build with all CSS inline and a strict Content-Security-Policy. It sets no cookies and loads no analytics or advertising tags, and its privacy notice (updated 9 October 2026) says so in three places.
- The site's stated position on prices: "We don't quote figures or show before-and-after photos." Prices are explained at the consultation, which has no fee. Session counts are not quoted online either.
- Treatments on the home page menu with no page of their own: Exosomes and PDRN (both under Hair, "by a doctor only"), Anti-wrinkle injections and Dermal fillers (under Injectables, "by a doctor only"), Cryotherapy, Muscle toning, Tattoo removal, Q-switch laser, Mole removal, Underarm peel, Anti-ageing treatment.
- Not on the site at all: hair extensions. Hair colour appears only in the journal.

### The 13 published articles

| Published | Slug | Words | Covers |
|---|---|---|---|
| 28 Sep | `first-consultation-questions` | 1,202 | What to ask at a skin consultation |
| 28 Sep | `how-to-use-a-steam-room` | 1,223 | Steam room etiquette and timing |
| 28 Sep | `massage-and-steam-after-the-gym` | 1,172 | Potli massage and steam after training |
| 28 Sep | `pre-bridal-timeline-winter-wedding` | 1,228 | When to start pre-bridal care |
| 28 Sep | `salon-facial-vs-clinic-facial` | 1,158 | Salon facial against medical facial |
| 14 Nov | `balayage-global-colour-or-streaks` | 1,235 | Hair colour choices |
| 14 Nov | `steam-room-or-sauna` | 1,307 | Steam room against sauna |
| 18 Nov | `fat-freezing-is-it-safe` | 1,205 | Fat freezing: pain, side effects, the rare risk |
| 18 Nov | `laser-hair-reduction-myths-and-facts` | 1,120 | Laser myths |
| 18 Nov | `laser-hair-reduction-or-waxing` | 1,109 | Laser against waxing |
| 5 Dec | `choosing-a-laser-hair-reduction-clinic-west-delhi` | 851 | How to choose a laser clinic |
| 5 Dec | `does-laser-hair-reduction-hurt` | 1,037 | Laser: pain, what a session feels like |
| 5 Dec | `fat-freezing-results-how-long` | 949 | Fat freezing: when results show, whether they last |

Gaps: no journal article for PRP, GFC, exosomes, PDRN, anti-wrinkle injections, fillers or weight management. Laser has four articles and none on cost. Fat freezing has two and none on cost or sessions.

## 2. What was wrong with the first ten drafts

The drafts in `articles/` (commit `9d2866d`) were sound on facts but did not fit the journal they were written for.

| Problem | What the live journal does | Fix applied |
|---|---|---|
| 1,400 to 1,600 words, 7 or 8 long question headings | 850 to 1,300 words, short question headings | Cut to 1,130 to 1,250 words, headings of 40 characters at most |
| Plain Markdown: blockquote calls to action, tables, checklists | A fixed set of components: opening picker, "At a glance" tiles, myth cards, steps, comparison table, suits/may not suit boxes, notes, one enquiry block, "Questions to bring" | Every article rebuilt on those components, and rendered in the live markup |
| Three WhatsApp and call blocks per article, hand-written links | One enquiry block, one questions box, one side rail, all built by the template | One of each, built by the renderer |
| A prompt asking the owner to add a starting price | The site does not quote figures online | Removed everywhere. Cost articles explain what decides the price and how to compare quotes |
| Several claims read through summaries, a few unsourced | Three live articles carry sources | Every attributed claim re-opened at source and logged in `articles/evidence/` |
| Two laser drafts and a "GFC vs PRP" draft counted as separate treatments | One primary query per page | Regrouped below |
| PDRN written as a facial skin booster | The menu lists PDRN under Hair | Reframed: what PDRN is, hair and skin evidence, with only the menu's statement about Leevora |

## 3. The distinct ten treatments

One article per treatment. Each has one primary query that no live page already holds.

| # | Treatment | File | Slug | Primary query | Angle the live site lacks |
|---|---|---|---|---|---|
| 1 | Laser hair reduction | `01` | `laser-hair-removal-cost-delhi` | laser hair removal cost in Delhi | What decides the price, how to compare two quotes |
| 2 | PRP for hair | `03` | `prp-hair-treatment-delhi` | PRP hair treatment in Delhi | What the trials show, who it helps, how to judge a clinic |
| 3 | GFC for hair | `04` | `gfc-hair-treatment-delhi` | GFC hair treatment in Delhi | What GFC is, how thin the evidence is, how it differs from PRP |
| 4 | Exosomes for hair | `05` | `exosome-hair-therapy-delhi` | exosome hair therapy in Delhi | Evidence, what Indian and US regulators say, what to ask |
| 5 | PDRN | `06` | `pdrn-salmon-dna-treatment-delhi` | PDRN treatment in Delhi | What salmon DNA is, hair and skin evidence, safety |
| 6 | Anti-wrinkle injections | `07` | `anti-wrinkle-injections-delhi` | anti-wrinkle injections in Delhi | A first-timer's guide: effect, duration, risks, who should inject |
| 7 | Dermal fillers | `08` | `dermal-fillers-delhi-lips-under-eyes` | dermal fillers in Delhi | Lips, under-eyes, the blood-vessel risk, dissolving |
| 8 | Fat freezing | `09` | `fat-freezing-cost-sessions-delhi` | fat freezing cost in Delhi | Cycles, sessions, comparing quotes |
| 9 | Weight management | `10` | `weight-loss-clinic-delhi-doctor-led` | weight loss clinic in Delhi | Doctor-led against a package, realistic pace, where fat freezing fits |
| 10 | Hair extensions | `11` (new) | `hair-extensions-delhi-types-care` | hair extensions in Delhi | Types, hair damage, care, comparing salon quotes |

Supporting piece, kept and revised: `02` `laser-hair-removal-face-upper-lip-chin-pcos` (primary query: laser hair removal for face). It is a second article on a treatment already in the ten, so it is scheduled after the ten, not counted among them.

From the owner's original list, hair colour is already covered by the live balayage article, and "head wash" is the live hair spa page.

## 4. Overlap rules: what each new article leaves to a live page

| New article | Leaves this to | How |
|---|---|---|
| 01 Laser cost | `does-laser-hair-reduction-hurt` (pain), `laser-hair-reduction-myths-and-facts`, `laser-hair-reduction-or-waxing`, `choosing-a-laser-hair-reduction-clinic-west-delhi`, `/laser/beard/` | One sentence and a link each |
| 02 Laser, face and PCOS | `does-laser-hair-reduction-hurt` (why the upper lip is sharper), myths, waxing | One sentence and a link each |
| 03 PRP | `/hair/prp/` (the visit, who carries it out) and draft 04 (PRP against GFC) | Links; no steps of the visit repeated |
| 04 GFC | `/hair/gfc/` (the visit) and draft 03 (PRP evidence) | Links |
| 05 Exosomes | Drafts 03 and 04 for PRP and GFC evidence | A three-column table and links |
| 09 Fat freezing cost | `fat-freezing-is-it-safe` (risks), `fat-freezing-results-how-long` (timeline) | One link each in the last section |
| 10 Weight management | `/body/weight-management/` (the programme), draft 09 (fat freezing or a weight plan first) | Links; the comparison is not repeated |
| 11 Hair extensions | `balayage-global-colour-or-streaks` (colour), `/hair/` (hair fall) | Links |

Wording kept in line with the live site:

- "Laser hair reduction" in running text. The searcher's "laser hair removal" appears in titles, descriptions and once or twice in the text, because that is what people type. The live laser page explains the difference.
- "Anti-wrinkle injections", "fat freezing", "weight-management programme". No device or brand names, except once in a Q&A where the reader's own search term is a brand.
- Session counts and durations are always attributed to a named source and never presented as Leevora's.

## 5. Publishing order

| Wave | Articles | Why first |
|---|---|---|
| 1 | 09 Fat freezing cost, 01 Laser cost, 10 Weight management | Service pages exist, every clinic statement is already on the site, no open gate beyond doctor review |
| 2 | 03 PRP, 04 GFC | Service pages exist. Publish together: they link to each other |
| 3 | 02 Laser for face and PCOS | Supporting piece; links to 01 |
| 4 | 07 Anti-wrinkle, 08 Fillers | No service page yet. Publish as a pair after the gates in `11-open-questions-for-owner.md` are answered, and ideally after each has a service page |
| 5 | 05 Exosomes, 06 PDRN | Highest regulatory sensitivity. Publish only after the doctor has answered the gates |
| 6 | 11 Hair extensions | Only after the service appears on the site and the methods are confirmed |

Two a week is a sensible pace: it keeps each article's "Keep reading" targets live when it goes up. An article whose "Keep reading" names an unpublished draft should swap in a live article until the draft is published.

## 6. Risks to weigh before publishing

1. **Exosomes.** The honest article on this topic has to report that India's health ministry guideline does not recommend this class of therapy for pattern hair loss in routine practice, and that the drug regulator says no cosmetic may be injected. That is a question about the service first and the article second. Have the doctor read `articles/05-exosome-hair-therapy-delhi.md` before deciding.
2. **Injectables with no service page.** Anti-wrinkle injections and fillers are on the menu as plain text. An article with nowhere to send a ready reader converts poorly. A short service page for each would do more for enquiries than the articles alone.
3. **Doctor review.** The client's own SEO standard says medical content is doctor-reviewed, sourced and dated. The live journal shows "Leevora Aesthetics editorial team" and no reviewer. Adding a reviewed-by line with the doctor's name and registration would help these articles more than any other single change, and it needs the doctor's consent.
4. **Images.** New articles have no cover or in-body pictures. Previews use a live article's cover as a labelled stand-in. Eleven covers are needed, in the site's existing style and with its "AI-generated image" alt text convention where it applies.
5. **Thin proof for hair extensions.** It is the only one of the ten the site does not mention. Publishing it alone would make the journal the only place a visitor learns the salon fits extensions.
