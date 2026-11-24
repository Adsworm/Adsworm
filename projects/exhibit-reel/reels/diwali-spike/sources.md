# Sources: The Diwali Spike, reel (24 Nov 2026)

The only data source is `docs/pipeline/2026-11-12/02-account-data.md`: 18 Meta ad accounts, read on 12 Nov 2026, anonymised. No client or account name appears in the reel or in this folder.

Every claim is taken from the film script that an independent reviewer checked on 20 Nov 2026 (`projects/films/diwali-spike/script.json`, `fact_notes`). No new claim was added for the reel.

| Said or shown | Source |
|---|---|
| ₹147 (September), ₹165 (October), ₹210 (Diwali week, 1 to 8 Nov) | cost per message conversation, all 18 accounts blended (total spend ÷ total conversations) |
| "We checked 18"; 8 clinics, 3 salons, 2 online stores, 5 others | the 18 accounts kept and their verticals |
| "Showing it a thousand times cost about 5% less. So did a click." | October vs September, median of 18 accounts: CPM −4.7%, cost per link click −5.1% |
| "People saw the ads. People clicked. A smaller share sent a message." | a rate, not a count: a click cost less while a conversation cost more. The three bars are an illustration and say so on screen |
| "Our reading: the customer was busy with the big online sales." | our reading, not a measured cause; the sheet is stamped "not a measured cause" |
| −5% and +12% on the slope card | −5% is the median account's ad price; +12% is the blended cost per conversation (₹147 to ₹165). September to October only |

## What the reel does not claim

- That ad prices rose, or that anything is back to normal. The days after Diwali are left out.
- Anything about ad prices in Diwali week. The close says "this October".
- "Enquiry" is a chat started from an ad, not a booking. The screen says so on beat 3 and under the axis.

## Checks

- **Voice:** Kokoro `am_michael` at speed 1.15 (free, Apache-2.0). `voice.py` matched 138 of 143 caption words directly; the other five are words the recogniser writes differently ("inquiry" for "enquiry", a number), and they take the time between their neighbours. Accent and tone were not judged by ear.
- **Picture:** one still per beat was looked at after each change.
