# From a query to a page decision

Start with demand the owner can observe. Use the available GSC history to find recurring queries and seasonality, then narrow to recent complete periods. Third-party organic keyword inventories can surface rankings outside the property's visible GSC rows. Label provider, market, device and retrieval date. A tracked keyword is a term the owner chose to monitor. Neither inventory describes every query the site ranks for.

## Find candidates

- Filter for comparison and switching language. A useful English RE2 starting pattern is `(?i)\b(vs|versus|compar(e|ed|ing|isons?)|alternatives?|competitors?|instead of|replacements?|better than|difference between|switch(ing)? from)\b`. Localize it. Review actual matches and exclusions, including branded navigational searches.
- `^(\S+\s+){7,}\S+$` finds eight or more whitespace-separated words in a trimmed query. Use it for question discovery in languages where spaces separate words. Word count does not establish AI usage or commercial intent. A two-word pricing query may matter more.
- Look for meaningful impressions, weaker CTR than the site's own comparable queries, and an existing page within reach. Positions 4 to 20 are a way to explore, never a promise of return. Average position can conceal different devices, markets and result formats. Avoid a fixed industry CTR curve.
- For topics with no first-party exposure, inspect competing results for a few representative queries. Record locale, device, date, format and which URLs recur. Identify the task answered and what firsthand evidence you can add. Keyword difficulty and volume are provider estimates. Sum near-duplicates only with an explicit overlap caveat.

## Run a Search Console pass

In Performance > Search results, set the property and search type. Use up to 16 months for seasonal context, then choose a recent complete window. Export Queries or use Query > Custom (regex) with each pattern above separately. A query can match both. For an English Queries CSV with whole counts and decimal-point positions, run locally:

```sh
python3 "<skill folder>/scripts/find_queries.py" Queries.csv --limit 20
```

The helper tags long queries, comparisons and possible refreshes independently. It sorts visible candidates by impressions, breaking ties by lower CTR (a fraction). Inspect shorter high-value terms separately. A shortlist does not measure missed clicks. Compare CTR within a similar position, market, device and intent before choosing.

Filter to one exact query and open Pages, or request query-by-page rows with matching filters. Separate Queries and Pages exports cannot identify the serving URL. Never pair them by row order. Preserve the query, window, clicks, impressions and position with the evidence for each URL. Check which title and H1 the visitor actually sees before proposing a rewrite.

For example, suppose “can I switch from Atlas without losing my invoices” has 2 clicks on 800 impressions at position 9. Its CTR is 0.25%. If Pages points to the import guide, verify invoice support, then propose a question heading and a two-sentence answer with the supported formats and limits. If the product cannot import invoices, say so. Without the Pages evidence, stop at the shortlist.

## Review internal links before editing

For a weekly pass, start with useful targets near positions 4 to 15. Search related pages for a passage where a visitor needs that answer. Use the target's own query language where natural. Show the owner a table with source URL, existing sentence, proposed anchor in context, canonical target, query position and date. Exclude self-links, redirects, duplicate links and irrelevant matches. A week with no useful link is fine. After an approved edit, verify the rendered link and [measure the target](measurement.md).

## Resolve intent before writing

For each promising cluster record query, supporting count and dates, serving URL, alternative URLs, buyer decision and first-party evidence. Inspect the real landing page. Ask what the reader must know or accomplish that the page does not yet provide.

| Situation | Decision |
| --- | --- |
| Right page already serves the intent but buries the answer | Refresh the relevant section. Write a natural heading and answer directly with a supported fact. |
| Page already answers well but result obscures its purpose | Inspect the displayed title, snippet and competing formats. Propose a specific title or description tied to visible content. |
| Two pages surface for one query | Examine which one serves each intent across dates. Keep both when each serves a distinct job. Consider consolidation only after checking conversions, inbound links and a relevant destination. |
| Different results and different buyer decision | Outline a new page only if it has distinctive evidence and a useful next step. Compare a sample of results before separating synonyms into URLs. |
| Page deserves discovery from another page | Find a real passage where the reader needs the destination. Propose source URL, sentence, anchor, target and reason. Check the target resolves to its intended canonical. |
| Already winning, low value, or evidence too thin | Preserve the page and explain what evidence would justify revisiting it. |

Example: a question about importing bookings already lands on an integration guide. If the guide shows only a supported file format, add the actual import steps and accepted fields there. A separate landing page for each phrasing would fragment the answer. If searchers instead want to compare two migration services, inspect those results and the evidence available for a comparison.

Return the strongest opportunities with the action, evidence and expected reader benefit. If asked for one change, choose one. Never turn a link count, word count, refresh cadence or search-volume cutoff into a publication target. [Search Console performance report](https://support.google.com/webmasters/answer/7576553) · [Google link guidance](https://developers.google.com/search/docs/crawling-indexing/links-crawlable)
