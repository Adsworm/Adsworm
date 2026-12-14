# Internal links map

For the developer. Three parts: links already written into the new articles, links to add on existing pages, and menu changes. Every target path was checked against the live sitemap on 13 December 2026.

Status: the links in part 1 are implemented in the article sources and visible in the previews. Parts 2 and 3 are changes to the live site and are **not implemented**: this session has no access to the website's source.

## 1. From the new articles (implemented in the sources)

Each article carries three kinds of link: links in the text, "Related" service doors, and three "Keep reading" cards.

| Article | Links in the text (anchor → target) | Related doors | Keep reading |
|---|---|---|---|
| 01 Laser cost | laser hair reduction → `/laser/` · beard laser for men → `/laser/beard/` · what a laser session feels like → `does-laser-hair-reduction-hurt` · choosing a laser hair reduction clinic in West Delhi → `choosing-a-laser-…` · laser hair reduction myths and facts → `laser-hair-reduction-myths-and-facts` · laser hair reduction or waxing → `laser-hair-reduction-or-waxing` | `/laser/`, `/laser/beard/`, `/first-visit/` | choosing a clinic (live), laser or waxing (live), 02 face and PCOS (draft) |
| 02 Laser, face and PCOS | laser hair reduction → `/laser/` · what happens at your first visit → `/first-visit/` · what decides laser hair removal cost in Delhi → 01 · does laser hair reduction hurt? → live · myths and facts → live · laser or waxing → live | `/laser/`, `/skin/consultation/`, `/first-visit/` | 01 (draft), does it hurt (live), myths (live) |
| 03 PRP | hair-fall consultation → `/hair/` · scalp consultation and care → `/hair/scalp/` · PRP for hair at Leevora → `/hair/prp/` · how GFC differs from PRP → 04 · questions to ask at a skin consultation → `first-consultation-questions` | `/hair/prp/`, `/hair/`, `/hair/scalp/` | 04 (draft), 05 (draft), first consultation questions (live) |
| 04 GFC | GFC at Leevora → `/hair/gfc/` · guide to PRP hair treatment → 03 · hair-fall consultation → `/hair/` · what to ask at a first consultation → live | `/hair/gfc/`, `/hair/prp/`, `/hair/` | 03 (draft), 05 (draft), first consultation questions (live) |
| 05 Exosomes | PRP for hair → `/hair/prp/` · GFC for hair → `/hair/gfc/` · does PRP work for hair? → 03 · how GFC differs from PRP → 04 · hair-fall consultation → `/hair/` | `/hair/`, `/hair/prp/`, `/hair/gfc/` | 03, 04, 06 (all drafts) |
| 06 PDRN | PRP at Leevora → `/hair/prp/` · exosome hair therapy → 05 · skin consultation → `/skin/consultation/` · hair-fall consultation → `/hair/` · your first visit → `/first-visit/` | `/hair/`, `/skin/consultation/`, `/first-visit/` | 05 (draft), salon or clinic facial (live), first consultation questions (live) |
| 07 Anti-wrinkle | pre-bridal timeline → `pre-bridal-timeline-winter-wedding` · skin consultation → `/skin/consultation/` · what a first visit involves → `/first-visit/` · questions to ask at a skin consultation → live · dermal fillers for lips and under-eyes → 08 | `/skin/consultation/`, `/first-visit/` | 08 (draft), first consultation questions (live), pre-bridal timeline (live) |
| 08 Fillers | guide to anti-wrinkle injections in Delhi → 07 · changes in skin colour → `/skin/pigmentation/` · skin consultation → `/skin/consultation/` · what happens at a first visit → `/first-visit/` · questions to ask at a skin consultation → live | `/skin/consultation/`, `/first-visit/` | 07 (draft), first consultation questions (live), pre-bridal timeline (live) |
| 09 Fat freezing cost | weight-management programme → `/body/weight-management/` · Fat freezing at Leevora → `/body/fat-freezing/` · is fat freezing safe? → live · how soon results show → live | `/body/fat-freezing/`, `/body/weight-management/`, `/first-visit/` | is it safe (live), results (live), 10 (draft) |
| 10 Weight management | weight-management programme at Leevora → `/body/weight-management/` · Fat freezing → `/body/fat-freezing/` · is fat freezing safe? → live · what decides fat freezing cost → 09 · what happens at your first visit → `/first-visit/` | `/body/weight-management/`, `/body/fat-freezing/`, `/first-visit/` | 09 (draft), is it safe (live), massage and steam after the gym (live) |
| 11 Hair extensions | hair-fall consultation → `/hair/` · scalp consultation → `/hair/scalp/` · The salon → `/salon/` · balayage, global colour and streaks → live | `/salon/haircut-styling/`, `/salon/hair-spa/`, `/hair/` | balayage (live), pre-bridal timeline (live), 03 (draft) |

Rule for "Keep reading": a card may only point at a published article. Where the table says "draft", publish that draft first or swap in a live article until it is published. The publishing order in `08-journal-reconciliation-and-plan.md` is built so the swaps are few.

## 2. Links to add on existing pages (not implemented)

Add each when its target is published. The sentence in the middle column is on the live page today. The text to add follows the site's voice and can be pasted as written.

### Service pages

| Page | Where (text on the page now) | Add |
|---|---|---|
| `/laser/` | Q&A "What does laser hair reduction cost?": "The price depends on the area and the number of sessions. It is explained at the consultation." | "Our guide to [what decides laser hair removal cost in Delhi](/journal/laser-hair-removal-cost-delhi/) shows how to compare two quotes fairly." |
| `/laser/` | Q&A "Is laser hair reduction suitable for Indian skin?" | "For the upper lip and chin, and for hair linked to hormones, read [laser for facial hair](/journal/laser-hair-removal-face-upper-lip-chin-pcos/)." |
| `/laser/beard/` | Q&A "How much does beard laser hair reduction cost?" | "[What decides the cost of laser hair reduction](/journal/laser-hair-removal-cost-delhi/) explains what to ask before you compare prices." |
| `/hair/prp/` | Q&A "What is the success rate of PRP?": "We don't quote success rates." | "For what the published trials report, and their limits, read [does PRP for hair work?](/journal/prp-hair-treatment-delhi/)" |
| `/hair/prp/` and `/hair/gfc/` | Q&A "PRP or GFC, which is better?": "Neither is ranked here." | "[How GFC differs from PRP, and what the evidence shows](/journal/gfc-hair-treatment-delhi/) sets the two side by side." |
| `/hair/gfc/` | Q&A "What is GFC hair treatment?" | "Our journal covers [what GFC is and how good the evidence is](/journal/gfc-hair-treatment-delhi/)." |
| `/hair/` | Q&A "Can you stop my hair fall?": "Nobody can promise that, and we won't." | "The journal looks at the evidence for [PRP](/journal/prp-hair-treatment-delhi/), [GFC](/journal/gfc-hair-treatment-delhi/) and [exosomes](/journal/exosome-hair-therapy-delhi/)." (Add the third link only once 05 is published.) |
| `/body/fat-freezing/` | Step 03 "A plan and its price": "you hear how many cycles the doctor suggests, and the price." | "Why the number of cycles decides the price is explained in [fat freezing in Delhi: what decides the cost?](/journal/fat-freezing-cost-sessions-delhi/)" |
| `/body/fat-freezing/` | Q&A "Is fat freezing a way to lose weight?" | "[A doctor-led weight loss clinic: what to expect](/journal/weight-loss-clinic-delhi-doctor-led/) covers the other route." |
| `/body/weight-management/` | Q&A "Is this a diet plan or a medical programme?" | "[What a doctor-led weight loss clinic does differently](/journal/weight-loss-clinic-delhi-doctor-led/) sets out what to expect and what to ask." |
| `/skin/consultation/` | Q&A "Will I see a dermatologist?" | Only after the gates for 07 and 08 are answered: "If you are thinking about injectables, read [anti-wrinkle injections: a first-timer's guide](/journal/anti-wrinkle-injections-delhi/) and [dermal fillers: lips, under-eyes and risks](/journal/dermal-fillers-delhi-lips-under-eyes/) first." |
| `/salon/haircut-styling/` | The line that links to the balayage article | Only after extensions are confirmed and on the menu: "Thinking about length or volume? Read [hair extensions: what to know before you pay](/journal/hair-extensions-delhi-types-care/)." |
| `/bridal/` | Q&A "What can a pre-bridal plan include?" | Same condition: a link to the hair extensions article, and to the anti-wrinkle article's wedding-timing section once 07 is live. |

The `/faq/` hub repeats the service pages' questions, so it should pick these links up from the same source.

### Published journal articles

| Article | Where | Add |
|---|---|---|
| `choosing-a-laser-hair-reduction-clinic-west-delhi` | Section with "What does the price include?" | "[What decides laser hair removal cost in Delhi](/journal/laser-hair-removal-cost-delhi/) goes through a quote line by line." |
| `first-consultation-questions` | "What should I ask about price?" | "Two worked examples: [laser hair reduction](/journal/laser-hair-removal-cost-delhi/) and [fat freezing](/journal/fat-freezing-cost-sessions-delhi/)." |
| `laser-hair-reduction-myths-and-facts` | "Hormones can change the picture too, for example when a condition or a medicine alters how hair grows." | "More in [laser for facial hair: the upper lip, the chin and PCOS](/journal/laser-hair-removal-face-upper-lip-chin-pcos/)." |
| `laser-hair-reduction-or-waxing` | "Hormones can play a part in how much hair returns, and some people need a top-up." | The same link, and "what a top-up means for the price" → 01. |
| `does-laser-hair-reduction-hurt` | "Thinner skin or more nerve endings, such as the upper lip" (table) and the paragraph after it | "For facial hair in particular, read [laser for the upper lip and chin](/journal/laser-hair-removal-face-upper-lip-chin-pcos/)." |
| `fat-freezing-is-it-safe` | "If a lower weight is the aim, ask us about the weight-management programme." | After it: "Here is [what a doctor-led weight loss clinic does](/journal/weight-loss-clinic-delhi-doctor-led/)." |
| `fat-freezing-is-it-safe` | "We will not quote you a figure" | "What decides it is in [fat freezing in Delhi: what decides the cost?](/journal/fat-freezing-cost-sessions-delhi/)" |
| `fat-freezing-results-how-long` | "If a lower weight is the aim, the weight-management programme is a different thing" | The same weight-management article link. |
| `balayage-global-colour-or-streaks` | "The price follows the same two things, length and technique." | Only after extensions are confirmed: "For added length, read [hair extensions: types, damage and care](/journal/hair-extensions-delhi-types-care/)." |
| `pre-bridal-timeline-winter-wedding` | The laser timing section | Once 07 is live: one sentence on why a first injectable should not be tried just before an event, linking to 07. |

### "Keep reading" on published articles

Today nearly every published article, including the two on fat freezing and the three on steam and massage, shows "Choosing a laser hair reduction clinic" as a card. Replace those filler cards as the new articles go live:

| Published article | Replace the laser filler cards with |
|---|---|
| `fat-freezing-is-it-safe` | 09 Fat freezing cost, 10 Weight management |
| `fat-freezing-results-how-long` | 09 Fat freezing cost, 10 Weight management |
| `choosing-a-laser-…`, `does-laser-…-hurt`, `laser-…-myths-and-facts`, `laser-…-or-waxing` | Add 01 Laser cost in place of the card each shares with all the others |
| `massage-and-steam-after-the-gym` | 10 Weight management in place of the laser card |
| `first-consultation-questions` | 07 Anti-wrinkle or 03 PRP in place of one of its three laser cards |
| `balayage-global-colour-or-streaks` | 11 Hair extensions in place of the laser card (after the gate) |

## 3. Menu and service pages (owner decision)

The home page menu lists Exosomes, PDRN, Anti-wrinkle injections and Dermal fillers as plain text with no link. Two options, in order of value:

1. Build a short service page for each (same shape as `/hair/prp/`), and link the menu row to it. The article then becomes the page's supporting read.
2. Until a page exists, link the menu row to the journal article. It is the only page on the site that explains the treatment.

Either way, the article's "Related" doors should gain the new service page when it exists. Add its title and one-line description to `articles/tools/assets.json` under `doors`, add the path to the article's `related` list, and render again.
