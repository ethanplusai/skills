---
name: search-console
description: Find quick wins, long questions, comparisons and refresh candidates in a Google Search Console Queries CSV. Use for query-to-page decisions. Two Pages exports for a decline belong to traffic-recovery.
---

# Search Console

Read [query and page opportunities](references/opportunities.md). Confirm property, market, search type, date range and device. Preserve original exports and avoid sending private queries to third parties.

Run `python3 "<skill folder>/scripts/find_queries.py" Queries.csv --limit 20` on an English Queries export. Tags overlap. A long comparison at position eight is one opportunity. Report visible query count and candidate count before limiting the list. A position filter is a starting point. Low CTR depends on intent, device, brand and result layout.

For each promising query, filter Search Console to the exact query and inspect Pages. Aggregate exports of Queries and Pages cannot establish a pair. If the page is unknown, label it unresolved and give the precise filter to run. Inspect more than one date before claiming two URLs compete.

Choose refresh, consolidate, create or leave alone. Give one concrete change and explain what evidence would reverse it. For example, a pricing comparison reaching an accurate comparison page might need clearer differences above the fold. A navigational query reaching the right login page can be left alone. Use [measurement](references/measurement.md) to define a follow-up for the same segment.
