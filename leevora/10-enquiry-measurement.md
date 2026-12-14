# Enquiry measurement for the journal

Goal: know which article produced which WhatsApp message, call and booking, without breaking a promise the site has already made to its visitors.

## 1. Baseline, verified on the live site (13 and 14 December 2026)

| Fact | Evidence |
|---|---|
| No analytics, tag manager or pixel on any page | No such script on the home page, `/book/`, `/laser/` or the journal. The Content-Security-Policy allows scripts and connections from the site's own origin only |
| The site publicly promises this | Privacy notice, updated 9 October 2026: "The website sets no cookies and runs no analytics or advertising tags." It adds that if Google Analytics or the Meta pixel are added, the notice "will change first", they "will load only if you accept them", and a "Cookie settings" link will appear on every page. `/faq/` repeats the promise |
| Enquiry links are labelled but nothing reads the labels | Every WhatsApp, call and directions link has `data-track` (`whatsapp_click`, `call_click`, `directions_click`) and `data-track-placement` (`article`, `article-ask`, `article-rail`, `dock`, `header`, `menu`, `footer`). No script listens for them |
| Every journal WhatsApp link sends the same message | "Hello Leevora Aesthetics, I was reading your journal and have a question." So today a WhatsApp enquiry cannot be traced to an article |
| The booking form already carries campaign tags | The form's script reads `utm_source`, `utm_medium` and `utm_campaign` from the address and posts them to `/api/lead.php` with the lead (each value: letters, digits, `_`, `-`, `.`, 60 characters at most). It also posts the page path |
| Article "Reserve" buttons lose the article | They link to plain `/book/`, so the lead's page is always `/book/` |
| Search Console | No verification tag on the site (DNS verification would not show). Not connected to this workspace, so indexing and queries cannot be read |
| The client's own standard | Its website brief names the events `call_click`, `whatsapp_click`, `generate_lead`, `directions_click`, `form_start`, and sets the rule "No health details in events or URLs" |

Conclusion: the journal can be measured properly today without adding a single tag. Analytics is a later, separate decision that the privacy notice has already put conditions on.

## 2. Layer 1: no tags, no cookies, no change to the privacy promise (recommended now)

### 2.1 One reference code per article in the WhatsApp message

Each article gets a three-letter code. The template appends it, with one letter for where the reader tapped, to the journal's existing message:

> Hello Leevora Aesthetics, I was reading your journal and have a question. (Ref FFC-A)

The message stays neutral. It does not name the treatment, which keeps to the "no health details in URLs" rule, and the reader can still edit it before sending. Reception reads the code off the first message.

| Code | Article |
|---|---|
| LHC | Laser hair removal cost |
| LHF | Laser for face, upper lip, chin, PCOS |
| PRP | PRP for hair |
| GFC | GFC for hair |
| EXO | Exosomes for hair |
| PDR | PDRN |
| AWI | Anti-wrinkle injections |
| DFL | Dermal fillers |
| FFC | Fat freezing cost |
| WMP | Weight management |
| HEX | Hair extensions |

Placement letters: `A` the enquiry block in the article, `Q` the "Ask us these on WhatsApp" link under "Questions to bring", `R` the side rail. The dock at the foot of the page keeps the site-wide message.

Implemented in: every article source (`ref`), the renderer, and all eleven previews. The 13 published articles should get codes the same way when the template is updated. Suggested: `FCQ` first consultation questions, `STM` how to use a steam room, `MSG` massage and steam, `PBT` pre-bridal timeline, `SFC` salon or clinic facial, `BAL` balayage, `SOS` steam or sauna, `FFS` fat freezing safety, `LMF` laser myths, `LOW` laser or waxing, `LCC` choosing a laser clinic, `LHH` does laser hurt, `FFR` fat freezing results.

### 2.2 Campaign tags on the article's "Reserve" buttons

The booking form already forwards them. The template only has to add them to the two article links:

```
/book/?utm_source=journal&utm_medium=article-cta&utm_campaign=ffc
/book/?utm_source=journal&utm_medium=article-rail&utm_campaign=ffc
```

`utm_campaign` is the article's code in lower case, not its topic. Implemented in the renderer and the previews.

Developer check needed: confirm `/api/lead.php` stores the three values with the lead and shows them wherever reception reads leads. The form sends them; what the server does with them could not be seen from outside.

### 2.3 Google Business Profile and other outside links

Tag every link that leaves a profile or a post, so the form records where a booking began:

| Where | Link |
|---|---|
| GBP website button | `https://leevoraaesthetics.com/?utm_source=google&utm_medium=organic&utm_campaign=gbp-listing` |
| GBP appointment link | `https://leevoraaesthetics.com/book/?utm_source=google&utm_medium=organic&utm_campaign=gbp-booking` |
| A GBP post about an article | `https://leevoraaesthetics.com/journal/<slug>/?utm_source=google&utm_medium=organic&utm_campaign=gbp-post` |
| Instagram bio | `...?utm_source=instagram&utm_medium=social&utm_campaign=bio` |

Note: a tag on an article address only reaches the lead record if the visitor books from that same page view's `/book/` link, because the site sets no cookies. That is a limit of the promise the site has made, and it is the right trade.

### 2.4 Search Console and Bing, with no tag on the site

- Verify `leevoraaesthetics.com` in Google Search Console as a Domain property with a DNS TXT record at the domain's registrar. Nothing is added to any page, so the privacy notice is unaffected.
- Submit `https://leevoraaesthetics.com/sitemap-index.xml` (or the sitemap address in `robots.txt`).
- In Bing Webmaster Tools, import the property from Search Console.
- Then connect Search Console in Adspirer (Settings → Connections) so query and indexing data can be pulled into the monthly report.

### 2.5 Calls

A call cannot carry a code. Reception asks one question on every first call and message that has no code: "What were you reading, or where did you find us?" and logs the answer.

### 2.6 The enquiry log

`enquiry-log-template.csv` has the columns. One row per first contact. Fifteen seconds each.

| Column | Values |
|---|---|
| date | 2026-12-20 |
| channel | whatsapp, call, form, walk-in |
| ref | The code in the message or the lead's `utm_campaign`, for example `FFC-A`. Blank if none |
| source_said | What the person said when asked: Google, Maps, Instagram, friend, signboard, journal |
| interest | The treatment asked about |
| booked | yes or no |
| attended | yes or no |
| started_treatment | yes or no |
| notes | Free text. No health details |

### 2.7 What to report each month

| Measure | Source |
|---|---|
| Enquiries by article and by placement (A, Q, R) | Log, `ref` column |
| Share of all WhatsApp enquiries that carry a code | Log |
| Bookings and attended consultations by article | Log |
| Clicks, impressions and top queries per article | Search Console |
| Article pages indexed | Search Console, Pages report |
| Calls, direction requests and website clicks from the profile | Google Business Profile performance |

A useful first target is simply coverage: within a month, nine in ten first contacts have either a code or an answer in `source_said`.

## 3. Layer 2: a first-party click count (optional, needs the owner's decision)

Codes only show the people who sent the message. To count taps, including taps on "Call", the site can post one small record to its own server when a labelled link is tapped: event, placement, article, page path. No cookie, no visitor identifier, nothing sent to a third party.

- Script: `articles/tools/enquiry-beacon.js`. It reads the `data-track` attributes that are already on the site.
- It must be served as a file from the site's own origin, because the Content-Security-Policy lists allowed inline scripts by hash.
- Server: a small `/api/event.php` that appends the record to a daily log and returns 204, storing no IP address against it.
- Before it goes live, the privacy notice needs one sentence, since it currently says the site "runs no analytics". Suggested: "We count taps on the WhatsApp, call and directions buttons, and which page they were on. The count holds no cookie, no device identifier and nothing that identifies you."

This is not installed, and the previews do not include it.

## 4. Layer 3: Google Analytics 4 or the Meta pixel (not recommended yet)

The privacy notice already sets the conditions: the notice changes first, the tags load only after the visitor accepts, and a "Cookie settings" link appears on every page. On top of that the Content-Security-Policy must be widened for the tag hosts. That is a consent banner on a site whose calm, tag-free experience is part of its positioning. Revisit when paid campaigns need conversion data that Layers 1 and 2 cannot give. If it is done, use the event names from the client's website brief (`whatsapp_click`, `call_click`, `directions_click`, `form_start`, `generate_lead`) with `placement` and `article` as parameters, and keep treatment names out of event values.

## 5. Status

| Item | Status |
|---|---|
| Reference codes and neutral message in the eleven new articles | Implemented in sources and previews. Not on the live site |
| Campaign tags on article "Reserve" buttons | Implemented in sources and previews. Not on the live site |
| Codes for the 13 published articles | Proposed above. Needs the template change |
| Tagged links on the Business Profile | Not done. Needs profile access |
| Search Console and Bing verification | Not done. Needs the domain's DNS |
| Enquiry log at reception | Template ready. Needs the owner to start it |
| First-party click count | Script written. Not installed. Needs the owner's decision and a privacy notice line |
