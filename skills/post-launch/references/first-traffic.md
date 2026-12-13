# Getting the first visitors to a new domain

Use this for a new product or domain. For a migration, start with lost URLs and the old traffic baseline. Keep the existing 30-day technical watch separate. The eight weeks below are suggested review points. Do not create a schedule or publish anything.

## Decide what a visit should accomplish

Name the buyer, the problem, one observable outcome (a qualified call, trial or completed demo), and how the owner will count it. Check what visitors see when they search the exact brand across search engines, relevant stores and GitHub. Flag collisions before recommending a name. Check that the homepage title names the product and category, that the product, pricing, about and working example are easy to find, and that the profile, pinned post and homepage agree about who benefits. Verify the favicon, WebSite name, Organization identity and sameAs links against actual owned profiles.

For day one, distinguish verified setup from owner tasks. Review the cutover report before recommending promotion. If there is a certificate or noindex blocker, plan privately and lead with the blocker. For a healthy launch check the following with the owner.

- Verify the Search Console domain property, Bing Webmaster Tools import and sitemap receipt. Keep an index and separate sitemaps by template when that helps diagnose coverage. Change lastmod only for real edits. Consider IndexNow for changed URLs on participating engines. Preserve existing verification records.
- Inspect the homepage and a representative URL per template. Compare live rendered content, status, canonical, robots headers, crawlable internal links and sitemap URLs. Check that important pages are reachable in a few clicks and have useful incoming links. Review CDN behavior for search crawlers separately from training preferences. Missing field performance data calls for a lab check and later review.
- Check analytics against first-party events. Keep AI referrals, organic search and identifiable campaign referrals separate. Record the starting date, complete reporting window and lead definition. Explicitly mark unverified dashboards.

## Get distribution before producing more pages

Choose two places where this buyer already asks for help. Bring back evidence of fit, such as a dated discussion, the question it raises and the current community rules. If you cannot verify a rule, label the channel unverified. Prefer one small, relevant audience over a generic list. Prepare a different asset for each channel.

| Where | What would earn attention | What to check first |
| --- | --- | --- |
| Reddit | Search for the buyer's problem plus Reddit. Find an active thread that already surfaces in search or a niche subreddit. Answer the problem fully, with the owner's affiliation up front. | Read the sidebar, wiki, pinned threads and posting windows. Check whether replies are welcome. For feedback, investigate r/SideProject or r/TestMyApp only when relevant. Avoid repeated pitches. |
| Hacker News | For a tool people can try, outline a Show HN with a working demo, technical hurdle and tradeoff. | Check [Show HN rules](https://news.ycombinator.com/showhn.html). Skip signup-only pages and requests for votes. Leave wording to the maker where human authorship is required. |
| DEV, Hashnode or Medium | Explain a hard implementation choice with a reproducible example. | Prefer a distinct angle or useful excerpt. Check attribution, indexing and canonical options before syndication. A duplicate can outrank the source. |
| Indie Hackers or Product Hunt | Share a real milestone with the experiment behind it, or prepare a launch demo with a clear first action. | Check product readiness, current eligibility and whether the maker can answer questions. Never solicit votes. |
| LinkedIn groups, Discord or Slack | Share a worked example in an approved discussion or showcase channel. | Check moderator permission and group rules. No unsolicited direct messages. |
| Quora or Stack Exchange | Answer a specific unresolved question completely. Disclose any connection and include only necessary references. | Check topicality, self-promotion and AI rules. If generated contributions are prohibited, leave the answer to the owner. |
| X, YouTube or TikTok | Show the actual task, result and product name on screen. Use a native guide or short demonstration. | Make the profile explain the benefit. Avoid engagement bait, generic replies and automated posting. Give the maker a plan for responding to real questions. |

**Run a two-week discovery experiment.** For a product with a distinctive name, try a self-contained demonstration with the name visible and no outbound link. Compare with a separate, relevant placement that permits a direct link. Tag permitted links by source, medium and campaign. Record date, audience, asset, replies, branded searches, referral sessions and qualified actions. Different audiences and simultaneous campaigns confound comparisons. A later brand search cannot be attributed to one post.

For example, a booking tool could show how to recover a cancelled appointment using a fictional calendar. A salon community gets the waitlist procedure and a discussion question. A developer audience gets a runnable example of avoiding double bookings. If the first gets replies but nobody can name the tool, improve the connection between the demo and the brand. If searches rise but trials stay flat, inspect the landing page and signup path before increasing output.

## Let search data decide what to build

| Review | Evidence | Decision |
| --- | --- | --- |
| Week 1 | Indexed and submitted URLs for each sitemap, plus sample inspections | Separate undiscovered, discovered and crawled URLs. Investigate links, rendering, duplication and canonical selection before assigning a cause. |
| Weeks 1 to 2 | Brand names, misspellings and non-brand clicks and impressions | Review matches manually. A brand lift after a launch can coexist with flat category discovery. |
| Weeks 2 to 4 | Question queries and the exact query's Pages tab | Add a supported answer to the serving page when the intent fits. Separate Queries and Pages exports cannot identify that page. |
| Weeks 3 to 6 | Impressions at average positions 11 to 30 and movement of those same queries into the top 10 | Inspect the current result and improve its answer or internal links first. Check device and market mix before interpreting movement. |
| Weeks 4 to 8 | Comparable 28-day trends, AI search reports where available, cited pages in Bing, referrals and qualified conversions | Separate missing reports from zero traffic. Keep citations, clicks, sessions and leads in their own units. Check whether growth reached the intended buyer. |

Use [Search Console](https://support.google.com/webmasters/answer/7576553) for the property's early signals. Third-party keyword tools can help investigate competitors. For a manual query filter try `^(who|what|why|how|when|where|is|can|does)\\b` in English. Localize it and inspect actual matches.

For a local comparison, supply two English Queries CSVs from the same property with equal complete periods, filters and search type. Use the full installed script path. Pass each reviewed brand spelling as a separate literal argument.

```sh
node "<post-launch folder>/scripts/first-traffic.mjs" earlier/Queries.csv later/Queries.csv "Paper Kite" PaperKite "Papr Kite"
```

The tool reads Top queries (or Query), Clicks, Impressions and Position. It reports only visible rows. The question and refresh lists each show up to 20 examples by impressions. Brand matching uses case-insensitive whole names. Inspect ambiguous names and variants. For movement, report the number reaching the top 10 over matched prior candidates, plus missing rows separately. No matched rows means unknown. Without exports, give the measurement plan and skip numbers.

**Expand in stages.** Verify the homepage is indexed and look for brand demand. Start a small set of commercial pages where evidence supports separate buyer decisions, such as pricing, a specific audience, alternatives or comparisons. Give each a clear offer, price or conditions, proof, one next action and contextual links. Use recurring questions to expand the strongest pages. Reserve programmatic expansion for genuinely distinct rows with verified facts, a working template, internal links and a sitemap whose coverage you can measure before scaling.

Return two channel recommendations, one concrete asset outline per channel, the first page decision and the next review date. Separate verified findings from owner actions. No posting, verification changes, URL submissions or account creation.

Report the fraction of the original 11-30 cohort still visible (`observedCoverage`) alongside the share of matched queries now in the top ten (`matchedTop10Rate`). If only one of ten queries remains and it moved up, report one observed promotion at 10% coverage. Do not generalize the matched rate to the nine missing rows. Null means no denominator.

Inspect `clickChange.brand` and `clickChange.nonBrand` separately. Report the visible change and the change among matched queries. A rise in branded clicks can hide a decline in non-brand search. Before-only and after-only clicks explain export coverage differences. Do not claim that missing queries lost all clicks or that every newly visible query was created by the campaign.
