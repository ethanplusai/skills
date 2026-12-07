# From a query to a page decision

Start with demand the owner can observe. Use the available GSC history to find recurring queries and seasonality, then narrow to recent complete periods. Third-party organic keyword inventories can surface rankings outside the property's visible GSC rows. Label provider, market, device and retrieval date. A tracked keyword is a term the owner chose to monitor. Neither inventory describes every query the site ranks for.

## Find candidates

- Filter for comparison and switching language. A useful English RE2 starting pattern is `(?i)\b(vs\.?|versus|compar(e|ed|ing|isons?)|alternatives?|competitors?|replacements?|better than|difference between|switch(ing)? from)\b`. Localize it. Review actual matches and exclusions, including branded navigational searches.
- `^(\S+\s+){7,}\S+$` finds eight or more whitespace-separated words in a trimmed query. Use it for question discovery in languages where spaces separate words. Word count does not establish AI usage or commercial intent. A two-word pricing query may matter more.
- Look for meaningful impressions, weaker CTR than the site's own comparable queries, and an existing page within reach. Positions 4 to 20 are a way to explore, never a promise of return. Average position can conceal different devices, markets and result formats. Avoid a fixed industry CTR curve.
- For topics with no first-party exposure, inspect competing results for a few representative queries. Record locale, device, date, format and which URLs recur. Identify the task answered and what firsthand evidence you can add. Keyword difficulty and volume are provider estimates. Sum near-duplicates only with an explicit overlap caveat.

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
