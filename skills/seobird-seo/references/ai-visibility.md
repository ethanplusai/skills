# AI visibility

For a full investigation read [the evidence guide](visibility-review.md). Use the [offline calculator](panel-input.md) on reviewed answer data. Keep each engine, language, search mode, market, period and prompt cohort separate.

## Match conclusions to observations

1. A crawler name on a manual request identifies a simulation. Only that test result is established. Confirm actual traffic with verified logs.
2. A readable page without answer samples leaves citations unknown. Never infer a zero or a future citation from crawlability.
3. An answer citing the site proves a citation. Visits and conversions remain unknown without their own evidence. If a report already includes AI results, keep the overall total unchanged and show AI as a subset.
4. Trace a disputed claim to its exact source. Check date, currency, plan and billing period against current facts. Prepare corrections for outdated third-party claims without sending. Do not change an accurate page to match a mistaken answer.

## Audit the path to the facts

If every route fails, fix the shared access barrier first. Preserve privacy, security and training choices. Check OAI-SearchBot for ChatGPT search, Claude-SearchBot for Claude search and PerplexityBot for Perplexity search.

If the canonical page loads, compare its raw and rendered text before prioritizing an alternate host. When key facts require scripts, first expose them in the initial HTML and check the alternate host too. For example, repairing an old shop redirect alone still takes a reader to an empty product listing. If the product already works without scripts, focus on the broken route. Retest both.

## Identify the beneficiary of each signal

Use a separate row per target. Award a mention for a name in the answer, a recommendation for positive buying advice and a link for an exact verified destination host. Treat lookalike hostnames and unlisted subdomains as external even when they contain the target name. A brand appearing only in a source article has indirect exposure.

Worked comparison: “Skip North because of its cancellation terms. Choose South for flexible bookings.” The only link points to North's terms.

| Brand | Named | Recommended | Linked |
| --- | --- | --- | --- |
| North | Yes | No | Yes |
| South | Yes | Yes | No |

For North the recommendation and link pair is **link only**. For South the positive recommendation stands without a link. An external review does not count as an owned link. A third product merely listed in the answer earns a mention alone.

## Calculate frequency

One completed answer is one observation, even with several links. Count answers with the requested signal, ignoring counts for other signals. Divide by usable answers.

- **No usable answers means unavailable.** Record null for every rate when all requests fail. A measured zero requires successful observations.
- If given valid answers, that is the denominator. Four linked among twelve valid answers plus three failures yields 4/12 or one third.
- If given attempts, remove failures once. With 16 attempts, 4 failures, 7 mentions and 2 linked answers, linked frequency is 2/12.

Sanity check a blank dashboard before calling it a decline. If yesterday had 9 completed responses and no mentions, yesterday measured 0%. If today has only timeouts, today's rate is unavailable. There is no measured trend.

Show numerator, denominator and failures separately. State the strongest supported finding, smallest action and how to verify it.
