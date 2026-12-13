# A 90-day search outcome study

**Status: protocol only.** No sites are enrolled and no results are claimed. Use only properties whose owners authorize measurement and separately approve any publication. Keep identifiable exports, query strings, customer records and account details private.

## Before the first change

Choose one primary outcome per site, for example qualified trial starts from organic landing sessions. Define eligibility, attribution, conversion delay and duplicate handling before reading results. Define an accessibility or conversion guardrail. Record a baseline covering at least four complete weeks where possible. A new domain with no history is a separate descriptive cohort.

Select similar URL clusters by page type, country, device mix and baseline trend. Randomize eligible clusters to an early change or delayed rollout where feasible. Record assignment and rejected candidates. Keep urgent repairs out of the experiment. For observational comparisons disclose selection bias, shared site changes and links crossing groups.

## Weekly record

Use one row per property alias, cohort, week and segment. Keep missing cells blank. Record source, time zone, filters and latest complete day. Use a private change log with the proposal date, approval, exact implementation, deployment, first verified recrawl and affected pages.

```csv
site_alias,cohort,week_start,segment,eligible_urls,submitted_urls,indexed_urls,impressions,clicks,prior_11_30,matched_prior,moved_top10,missing_prior,organic_sessions,qualified_conversions,ai_referrals,successful_prompts,cited_answers,notes
```

Separate brand and non-brand queries with reviewed aliases. Measure indexing within the same submitted set. Track top-ten movement over matched prior queries and show missing counts. Use the same prompts, providers and search settings to monitor AI citations. Keep referrals separate from citations. Never add overlapping report totals.

## Readout

At days 30, 60 and 90 show counts, rates and coverage. For established sites compare the exposed group's change with the comparison group's change over matched complete windows. Report site-level results, uncertainty by independent cluster, instrumentation gaps and plausible competing causes. If the cohort is too small or the pages have not been recrawled, report that limitation. Conversions whose attribution window remains open are immature. Preserve negative results and separate recommendations from changes that actually went live.
