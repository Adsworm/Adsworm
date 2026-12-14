# Leevora journal: eleven articles in the journal's own format

Revised 14 December 2026. These replace the ten plain-Markdown drafts of 13 December. Start with `../08-journal-reconciliation-and-plan.md` for what changed and why.

## Status

| What | Status |
|---|---|
| **Reviewed** | Live site re-crawled (53 URLs, 13 journal articles). Every attributed claim in all eleven articles opened at its source and logged in `evidence/`. Previews checked against the live design at desktop and phone widths |
| **Implemented** | In this repository only: eleven article sources, eleven previews, renderer, validator, evidence logs, links map, measurement kit |
| **Deployed** | Nothing. This work has no access to the website's source or hosting |
| **Indexed** | Not applicable to the new articles (not published). Indexing of the live site could not be checked: Search Console is not connected |

## The articles

| # | Slug (`/journal/<slug>/`) | Primary query | Ref | Words | Claims logged | Preview | Before publishing |
|---|---|---|---|---|---|---|---|
| 01 | `laser-hair-removal-cost-delhi` | laser hair removal cost in Delhi | LHC | 1236 | 17 | [preview](preview/laser-hair-removal-cost-delhi.html) | Doctor review |
| 02 | `laser-hair-removal-face-upper-lip-chin-pcos` | laser hair removal for face | LHF | 1249 | 28 | [preview](preview/laser-hair-removal-face-upper-lip-chin-pcos.html) | Doctor review |
| 03 | `prp-hair-treatment-delhi` | PRP hair treatment in Delhi | PRP | 1247 | 37 | [preview](preview/prp-hair-treatment-delhi.html) | Doctor review |
| 04 | `gfc-hair-treatment-delhi` | GFC hair treatment in Delhi | GFC | 1249 | 33 | [preview](preview/gfc-hair-treatment-delhi.html) | Doctor review |
| 05 | `exosome-hair-therapy-delhi` | exosome hair therapy in Delhi | EXO | 1249 | 31 | [preview](preview/exosome-hair-therapy-delhi.html) | Hold: regulatory gate |
| 06 | `pdrn-salmon-dna-treatment-delhi` | PDRN treatment in Delhi | PDR | 1249 | 26 | [preview](preview/pdrn-salmon-dna-treatment-delhi.html) | Hold: owner must confirm use and product |
| 07 | `anti-wrinkle-injections-delhi` | anti-wrinkle injections in Delhi | AWI | 1249 | 30 | [preview](preview/anti-wrinkle-injections-delhi.html) | Hold: injector's qualification |
| 08 | `dermal-fillers-delhi-lips-under-eyes` | dermal fillers in Delhi | DFL | 1249 | 35 | [preview](preview/dermal-fillers-delhi-lips-under-eyes.html) | Hold: under-eye and safety answers |
| 09 | `fat-freezing-cost-sessions-delhi` | fat freezing cost in Delhi | FFC | 1132 | 11 | [preview](preview/fat-freezing-cost-sessions-delhi.html) | Doctor review |
| 10 | `weight-loss-clinic-delhi-doctor-led` | weight loss clinic in Delhi | WMP | 1245 | 32 | [preview](preview/weight-loss-clinic-delhi-doctor-led.html) | Doctor review |
| 11 | `hair-extensions-delhi-types-care` | hair extensions in Delhi | HEX | 1247 | 38 | [preview](preview/hair-extensions-delhi-types-care.html) | Hold: service not on the site |

Articles 01 and 03 to 11 are the ten distinct treatments. Article 02 is a supporting piece on laser for facial hair. Open the previews in a browser from a checkout of this repository: they are complete pages with local copies of the site's fonts and images, marked "Preview · not live" and set to noindex.

## Folder map

| Path | What it is |
|---|---|
| `NN-<slug>.md` | Article source: frontmatter plus Markdown with `:::` component blocks |
| `evidence/NN-<slug>.md` | Evidence log: each claim, its source, the source's own words, and what was corrected |
| `preview/<slug>.html` | The article rendered in the live journal's markup |
| `preview/assets/` | Local copies of the live site's images and fonts, for the previews only |
| `tools/FORMAT.md` | The source format, voice rules, evidence rules and clinic facts verified on the live site |
| `tools/render.py` | Builds the previews by cloning components from saved live pages in `tools/donors/` |
| `tools/check.py` | Enforces the journal's conventions on every source |
| `tools/fetch_source.py` | Opens a cited page and prints the words around a pattern |
| `tools/enquiry-beacon.js` | Optional first-party click counter. Not installed. See `../10-enquiry-measurement.md` |
| `00-editorial-brief.md` | The brief for the first drafts. Superseded by `tools/FORMAT.md` |

```bash
python3 leevora/articles/tools/check.py
```

```bash
python3 leevora/articles/tools/render.py
```

## For the website developer

The site's source was not available, so nothing here is wired into the build. Each article maps onto the journal's existing components one to one.

1. **Content model.** Each source's frontmatter gives the title, description, slug, tag, headline, breadcrumb label, read time, date, "In short" text, related doors and keep-reading cards. The body blocks map to the existing components: `:::pick` to the opening picker, `:::glance` to "At a glance", `:::myths`, `:::steps`, `:::compare`, `:::fit`, `:::note`, `:::cta` to the enquiry block, `:::ask` to "Questions to bring", `:::faq` to "Questions and answers", `:::sources` to "Sources". The preview HTML shows the exact markup each produces.
2. **Schema.** Keep the journal's existing graph (BlogPosting, MedicalWebPage, BreadcrumbList). Add FAQPage from the `:::faq` block only, as the live balayage article does. Article 11 is a salon piece: WebPage, not MedicalWebPage.
3. **Enquiry links.** Append the article's code to the journal's WhatsApp message, with `-A`, `-Q` or `-R` by placement, and add the three campaign tags to the article's two "Reserve" links. Exact strings are in `../10-enquiry-measurement.md`. Add no script: the Content-Security-Policy and the privacy notice both rule it out for now.
4. **Images.** Each article needs a cover in the site's style. The previews borrow a live article's cover (`coverFrom`) as a stand-in.
5. **Internal links.** Apply `../09-internal-links-map.md` as each article is published. A "Keep reading" card may only point at a published article.
6. **Reviewer line.** If the doctor agrees, add "Reviewed by" with the doctor's name and registration to clinical articles, on the page and in the schema.
7. **After each deploy.** Confirm the URL is in the sitemap, then request indexing in Search Console. Publish in the order given in `../08-journal-reconciliation-and-plan.md`.

## For the owner

Read `../11-open-questions-for-owner.md`. Five articles are on hold until its gates are answered: exosomes, PDRN, anti-wrinkle injections, dermal fillers and hair extensions.
