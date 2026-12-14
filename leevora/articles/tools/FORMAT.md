# Journal article source format

One Markdown file per article in `leevora/articles/`. The renderer (`tools/render.py`) turns each file into the live journal's own markup, cloned from saved live pages, and writes `preview/<slug>.html`. `tools/check.py` enforces the rules below. The worked example is `09-fat-freezing-cost-sessions-delhi.md`.

```bash
python3 leevora/articles/tools/check.py leevora/articles/09-fat-freezing-cost-sessions-delhi.md
```

```bash
python3 leevora/articles/tools/render.py leevora/articles/09-fat-freezing-cost-sessions-delhi.md
```

## Frontmatter

| Field | Rule |
|---|---|
| `title` | Page title, 60 characters at most, sentence case, primary keyword early |
| `description` | 120 to 160 characters, says what the reader gets |
| `slug` | Lower case, hyphens. The URL is `/journal/<slug>/` |
| `tag` | One of the live tags: Laser, Hair, Skin, Body, Salon, Wellness, Men, Bridal |
| `h1` | The on-page headline, 70 characters at most |
| `crumb` | Breadcrumb label, 28 characters at most |
| `readTime` | "5 min read" (about 220 words a minute) |
| `date`, `dateLong` | "2026-12-13" and "13 December 2026" |
| `inShort` | The "In short" box: 35 to 65 words, the direct answer, plain text only |
| `coverFrom` | Slug of a live journal article whose cover stands in until this article has its own image |
| `waText` | The prefilled WhatsApp message. Use the live journal's sentence, "Hello Leevora Aesthetics, I was reading your journal and have a question." The article is identified by `ref`, not by naming the topic in the link |
| `ref` | 3 or 4 capital letters, unique per article. The renderer appends "(Ref XXX-A)", "-Q" or "-R" to `waText` for the in-article block, the questions box and the side rail |
| `primaryKeyword`, `secondaryKeywords` | For the record. The primary keyword must appear in the title, description, h1 or inShort |
| `related` | 2 to 4 service "doors", each an href that exists in `tools/assets.json` under `doors` |
| `keepReading` | Exactly 3 items `{slug, tag, title}`: live articles or other drafts |
| `medical` | Optional, default true. Set false for salon and wellness pieces |

## Body

Before the first `##`: exactly one `:::pick` block. Then 6 to 8 sections. Each section starts `## A short question?` (40 characters at most) and its first block is a plain paragraph that answers the question directly.

Plain paragraphs become body text. Lines starting `- ` become a bullet list. Inline Markdown: `[text](/path/)`, `**bold**`, `*italic*`. Do not write WhatsApp or phone links by hand; the components carry them.

| Block | Syntax | Use |
|---|---|---|
| Opening picker | `:::pick Legend question?` then 3 lines `Chip :: Panel text` | Three reader situations, each with a two-sentence answer |
| At a glance | `:::glance` then 3 or 4 lines `Label :: Text` (label 16 characters, text 30) | Once per article, in the first or second section |
| Myths | `:::myths` then lines `Myth :: Fact` | Tap-to-reveal cards |
| Steps | `:::steps` then 3 to 5 lines `Title :: Text` | A sequence: a visit, a checklist in order |
| Compare | `:::compare` then a Markdown table whose first header cell is empty, with 2 or 3 data columns | Side-by-side facts |
| Fit | `:::fit Left title \| Right title` then `+ item` and `- item` lines, 2 to 5 a side | Who it tends to suit, and who it may not |
| Note | `:::note butter Title` or `:::note blush !Title` then a paragraph | One aside. `!` adds the warning glyph. Use blush for cautions |
| Enquiry block | `:::cta One or two short sentences.` | Exactly once, about two thirds down. Carries Reserve, WhatsApp and call |
| Questions to bring | `:::ask` then 4 to 6 lines `- Question?` | Exactly once, in the last section. Carries "Ask us these on WhatsApp" |
| Q&A | `:::faq` then `### Question?` and an answer paragraph, 3 to 5 questions | After the last section. Becomes the "Questions and answers" block and FAQ schema |
| Sources | `:::sources` then 2 to 5 lines `- Author. [Title](https://...). Publisher or journal, year. Accessed 13 December 2026.` | Last block |

Every block ends with a line containing only `:::`.

Length: 800 to 1,350 words counting everything a reader sees. The live articles run 850 to 1,300.

## Voice, from the live journal

- Short sentences. Plain words. Answer first, then the reason.
- "We" is the clinic. "You" is the reader. No exclamation marks, no em dashes.
- Never promise a result, a number of sessions or a figure. "Results vary from person to person."
- No prices in rupees. The site's line is that the price is explained at the consultation, which has no fee.
- No before-and-after claims, no "best", "painless", "guaranteed", "safe and effective".
- Name the risk the reader would otherwise find on a search page, plainly.
- No brand or device names, except once in a Q&A where the reader's own search term is a brand.
- Delhi detail only where it is true and useful: Subhash Nagar Metro Station (Blue Line, Gate no. 3), West Delhi, open every day 10:30 am to 8:00 pm.
- At most one Q&A in Roman Hindi, and only where the search term is itself Roman Hindi.

## Evidence rules

- Every number, quotation and attributed statement must be checked against the page it cites, opened directly on the day. A search-result snippet or a summary is not a check.
- Attribute in the sentence ("Cleveland Clinic says ...") and list the source under `:::sources`.
- Say who funded a study when the maker did. Say when a trial was small or short.
- A claim with no source is either general knowledge a doctor would not dispute, or it comes out.
- What Leevora does comes only from the live site, never from a source and never from assumption.
- Each article has an evidence log in `evidence/<file name>` listing every checked claim, the source URL, the supporting words copied from the source, and the result.

## Clinic facts verified on the live site, 13 December 2026

- Leevora Aesthetics, 2nd Floor, Plot 52, WZ-112B, near Subhash Nagar Metro Station (Blue Line, Gate no. 3), Meenakshi Garden, New Delhi 110018. Parking below. Open every day, 10:30 am to 8:00 pm. Phone +91 80764 67352.
- The consultation has no fee. A skin analysis comes first (home page: "A skin analysis first, for everyone"). The price of any treatment is explained at the clinic before anything begins. The site says "We don't quote figures or show before-and-after photos."
- Laser hair reduction and fat freezing: "assessed and overseen by a qualified doctor, and a trained therapist carries out the session."
- PRP and GFC: carried out by a qualified doctor. Pages: `/hair/prp/`, `/hair/gfc/`.
- The home page menu lists, with no page of their own: Exosomes "(by a doctor only)" and PDRN "(by a doctor only)", both under Hair; Anti-wrinkle injections and Dermal fillers "(by a doctor only)" under Injectables.
- Weight-management programme: doctor-led assessment, then a plan for food, movement, sleep and routine with follow-up. No figure promised. Page: `/body/weight-management/`.
- Not on the site anywhere: hair extensions. Hair colour appears only in the journal (the balayage article).
