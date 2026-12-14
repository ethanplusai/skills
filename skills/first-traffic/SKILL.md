---
name: first-traffic
description: Plan how to get a new site its first qualified visitors and measure branded versus discovery traffic over eight weeks. Use for distribution after launch, outside deployment and technical cutover.
---

# First traffic

Choose one audience, one urgent job, a public destination and a measurable action such as a completed demo. Check the destination and analytics event first. Without a baseline, mark it unknown and describe how to collect it.

## Get the first signal

- Days 1 to 3. Find two recent public conversations about that exact problem. Verify community rules, dates and audience before naming a channel. If browsing is unavailable, give search terms and selection criteria. Pick one useful artifact such as a calculator or before-and-after walkthrough.
- Days 4 to 7. Draft a complete answer that helps even without a click. Disclose affiliation. Include a link only where permitted. Provide a distinct source tag per placement, without personal data. Keep drafts unsent unless authorized. Log visits and qualified actions separately.
- Weeks 2 to 4. Compare qualified actions per visit and effort per channel. Zero visits calls for checking placement and link tracking. Visits without qualified actions call for checking the promise, audience and conversion path. Set a review date and a stop condition.
- Weeks 5 to 8. Follow initial discovery queries. Improve a page that already serves the task, then repeat the same measurement. Avoid attributing organic growth to a specific post without evidence.

With two comparable English Search Console Queries exports, run `node "<skill folder>/scripts/first-traffic.mjs" before.csv after.csv "Brand" "Alias"` using Node 20+. Supply actual brand variants. Inspect ambiguous names. Report brand and non-brand click deltas, how many prior position 11 to 30 terms remain visible and how many moved into the top ten. If one of ten is visible and it improved, report one observed move with 10% coverage. Show missing data separately.
