---
name: traffic-recovery
description: Diagnose a fall in organic clicks with two Search Console Pages exports, migration dates or analytics evidence. Reconcile gains, missing URLs and losses before assigning a cause.
---

# Traffic recovery

Start with [traffic diagnosis](references/traffic.md). Confirm the same property, search type, timezone, filters, export limits and equal complete date windows. Distinguish clicks from analytics sessions. If the metrics disagree, check tracking and attribution before concluding rankings fell.

Run `python3 "<skill folder>/scripts/compare_pages.py" before.csv after.csv --limit 10` on English Pages exports. Reconcile visible change as matched gains minus gross matched losses plus after-only clicks minus before-only clicks. A missing row may be a reporting limit. Check redirects and canonical changes before grouping old and new paths.

Rank matched losses by share of gross matched losses. If one URL loses 90 clicks and another gains 60, the first accounts for the entire gross loss. The net drop is 30. No matched URLs means no comparable page cohort.

For the priority page separate exposure changes from CTR changes. Inspect query and device mix, deployment history, coverage and seasonal context. Stable impressions with lower CTR justify checking the actual results page before rewriting. Return the calculation, one plausible alternative explanation, a discriminating check and a dated follow-up. Avoid attributing an update or prescribing a rollback from timing alone.
