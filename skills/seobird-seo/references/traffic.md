# Diagnose a change in organic traffic

Start by naming the metric that actually fell. Search Console (GSC) clicks count visits from search results under its reporting rules. Analytics sessions depend on collection, attribution and session rules. A drop in one is a reason to inspect the other. Their absolute totals need not match.

## Reconcile the report

When Pages exports are supplied, run the local comparison before drafting conclusions. Reconcile visible click change as matched gross gains minus matched gross losses plus after-only clicks minus before-only clicks. The last two terms describe coverage in the exports. Never assign a per-page loss or gain to a URL visible on only one side. Use the full matched gross loss as the denominator even when the displayed list is truncated. If matched_pages is zero, say the cohorts cannot be compared. Only discuss stable impressions on rows that actually provide both values. Name the highest-priority check and the result that would change your advice.

## Build comparable windows

1. Record the property, source, last complete date, time zone, search type, filters and aggregation. Use equal completed windows with the same mix of weekdays. Consult a longer daily or weekly series for holidays, seasonality and earlier step changes. Use year-over-year context when available. Exclude partial days from both sides.
2. Get daily property totals first. Then get page rows for both windows, and query rows for the pages driving the difference. Match normalized identifiers carefully: preserve meaningful locale, subdomain, case and parameter differences. Check migrations, canonicals and property changes before grouping URLs.
3. Separate branded and nonbranded queries with a reviewed list of brand variants. Check market, device and search appearance where material. Segment progressively: highly granular requests can hide low-volume rows. GSC query tables can omit anonymized data or return only top rows. Two independent Queries and Pages CSVs have no join key. Request query-by-page data, or filter to the query in GSC and export its Pages tab.
4. Compute signed change as current minus prior. Rank pages by lost clicks in absolute terms, show offsets from gaining pages, and compare visible-row change with the source total at the same aggregation. Missing rows in capped exports are unknown. Do not silently fill them with zero. A prior zero makes percentage change undefined.

For English GSC Pages CSVs with whole-number counts, optionally run the helper in this skill's folder, from the folder that holds the exports, by its full path:

```sh
python3 <skill folder>/scripts/compare_pages.py before/Pages.csv after/Pages.csv --limit 8
```

Confirm dates, property and filters yourself; they are not in a Pages CSV. Output includes visible totals for each export, CTR fractions, average position when the export has it, the exposure and response terms below for each matched row, each loss's share of the matched loss, and counts of rows seen in only one export. A loss that is a small share of the total and within normal weekly variation is usually not the story. Compare matched change with the daily property series before explaining a sitewide drop. If the exports are localized or use formatted counts, normalize a copy with the correct locale or analyze manually.

## Separate exposure from response

Calculate aggregate CTR as total clicks divided by total impressions. An unweighted mean of row CTRs distorts the result. For a comparable segment with impressions in both windows, split the click difference into two descriptive terms:

- Exposure term: (current impressions minus prior impressions) multiplied by prior CTR.
- Response term: current impressions multiplied by (current CTR minus prior CTR).

Their sum equals the click change before rounding. The decomposition uses the prior CTR as its baseline. It does not identify a cause. If one window has no impressions, report counts and leave that window's CTR undefined.

Example: a pricing page went from 2,000 impressions and 100 clicks to 1,500 and 60. CTR went from 5% to 4%. Of the 40 fewer clicks, 25 correspond to fewer impressions at the prior rate, and 15 to lower CTR at the new volume. If the property lost 30 clicks overall, this page lost more than the net decline. Look for gains elsewhere before describing its share.

| Pattern | Check next | What would change the recommendation |
| --- | --- | --- |
| Impressions fell across similar queries, page remains indexed | Demand, seasonality, market, ranking distribution, recent releases | Falling demand at stable positions argues against rewriting the title |
| Comparable queries still show but fewer people click | Current results on the same device and market, title link, richer competing formats | A changed query mix can explain the average without any snippet problem |
| One directory disappeared on a single date | Status, rendered content, robots, index eligibility, chosen canonical, migrations | A canonical pointing to the wrong locale calls for a technical fix |
| GSC stable, organic sessions or signups fell | Landing URLs, consent or tag releases, channel rules, funnel events and checkout | Confirm collection before prescribing a content change |
| Site redesign or migration near the drop | Daily series for the affected pages: does the step start on the release date? Then the template's title, rendered content, canonicals and internal links before and after | A step on the release date points at the release; one that starts elsewhere and matches an announced update points at the update |
| Whole site affected | Reporting interruptions, manual actions, security notices, server errors, announced search changes | Timing alone cannot attribute the loss to an algorithm update |

For small counts show the counts and the range of normal weeks. A fall from two clicks to one does not justify a redesign. End with the page or segment to investigate, evidence for it, and the next discriminating check. [Google's traffic-drop workflow](https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops) · [Search Analytics data and limits](https://developers.google.com/webmaster-tools/v1/how-tos/all-your-data)
