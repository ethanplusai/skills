---
name: programmatic-seo
description: Plan a repeatable landing page template or review a CSV for programmatic SEO. Identify duplicate intent, missing facts and stale evidence before building a pilot.
---

# Programmatic SEO

Read [the pilot guide](references/programmatic.md). Start with one example of a decision that changes when the entity changes. If only the heading changes, keep one useful page. Compare representative search results for each intended market when available. Separate evidence of demand from the ability to answer it.

## Inspect the proposed inventory

Create a working CSV from the supplied records. Preserve the original. Use one proposed URL per row. Set task to a stable grouping key for the reader's job, fact to the distinguishing verified answer, source to its provenance and verified to its ISO date. Leave unknowns blank. Have the owner confirm the freshness window or label your assumption.

```csv
url,task,fact,source,verified
/a-to-b,send contacts from A to B,Requires Pro on A,setup manual section 4,2026-06-05
/b-to-a,send contacts from B to A,,,
```

Run `python3 "<skill folder>/scripts/pilot.py" inventory.csv --verified-since 2026-06-01` using the applicable cutoff. This example leaves the reverse direction on hold. The check compares exact normalized strings. Manually inspect synonyms, impossible dates, source reliability, usage rights, and whether repeated values really represent the same job. A candidate is ready for inspection only.

Return a sample URL map with merge, hold and pilot decisions, fields each block uses and one rendered example. Pick a typical, a sparse and a high-value case. Define a stop rule for duplicate answers, bad joins or unsupported claims. Track eligibility, qualified visits and actions separately. Keep publishing behind explicit approval.
