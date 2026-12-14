# AI visibility

For a full investigation read [the evidence guide](visibility-review.md). Use the [offline calculator](panel-input.md) on reviewed answer data. Keep each engine, language, search mode, market, period and prompt cohort separate.

## Match conclusions to observations

1. A crawler name on a manual request identifies a simulation. Only that test result is established. Confirm actual traffic with verified logs.
2. A readable page without answer samples leaves citations unknown. Never infer a zero or a future citation from crawlability.
3. An answer citing the site proves a citation. Visits and conversions remain unknown without their own evidence. Copy an inclusive total unchanged. An AI breakdown explains part of the total. Adding it counts visits twice and subtracting it gives only the non-AI remainder.
4. Trace a disputed claim to its exact source. Check date, currency, plan and billing period against current facts. Prepare corrections for outdated third-party claims without sending. Do not change an accurate page to match a mistaken answer.

## Audit the path to the facts

If every route fails, fix the shared access barrier first. Preserve privacy, security and training choices. Check OAI-SearchBot for ChatGPT search, Claude-SearchBot for Claude search and PerplexityBot for Perplexity search.

If the canonical page loads, compare its raw and rendered text before prioritizing an alternate host. When key facts require scripts, first expose them in the initial HTML and check the alternate host too. For example, repairing an old shop redirect alone still takes a reader to an empty product listing. If the product already works without scripts, focus on the broken route. Retest both.

## Identify the beneficiary of each signal

For answer transcripts, use [text mode](panel-input.md#text-mode). Separate visible prose from destination URLs and source titles. For each reply, list the literal names the assistant advises the buyer to choose in `picks`. Include conditional selections for the audience specified. Exclude rejected options, neutral listings and opinions attributed only to someone else. Review ambiguous advice in context. Run the calculator once per brand with the same picks and links.

First isolate the requested brand. Underline its name in the answer, identify who the buyer is advised to choose, then read each destination hostname. These are three independent tests. A losing option still gets a mention. A positive suggestion supported solely by press coverage gets a recommendation and zero owned links.

Use a separate row per target. Award a mention for a name in the answer, a recommendation for positive buying advice and a link for an exact verified destination host. Treat lookalike hostnames and unlisted subdomains as external even when they contain the target name. A brand appearing only in a source article has indirect exposure.

Worked comparison: “Skip North because of its cancellation terms. Choose South for flexible bookings.” The only link points to North's terms.

| Brand | Named | Recommended | Linked |
| --- | --- | --- | --- |
| North | Yes | No | Yes |
| South | Yes | Yes | No |

For North the recommendation and link pair is **link only**. For South the positive recommendation stands without a link. An external review does not count as an owned link. A third product merely listed in the answer earns a mention alone.

## Verify the report against the reviewed answers

Run the calculator with `--include-ids` when you need to audit the evidence. Check each reported count against the matching IDs. Keep failed attempts separate from every signal. Use one completed-answer denominator for all three rates in the same cohort. If a draft credits the wrong brand or counts a reviewer as the assistant, correct the underlying annotation and rerun. Keep IDs local unless approved for sharing.

## Measure only the requested signal

- Missing data → unknown. Zero completed answers means the rate is unavailable. Never fill an empty panel with 0%.
- Measured zero → a successful sample with no matches.
- Completed answers → use the count directly. For example, three linked answers among fifteen valid replies plus two timeouts gives 3/15 = 20%.
- Total attempts → subtract failures once. With 48 attempts, 8 failures, 22 mentions and 6 recommended answers, recommendation frequency is 6/(48−8) = 6/40 = 15%. Ignore the 22 mentions when calculating this rate.

Count each matching answer once even if it contains several links. For actual reports run the [calculator](panel-input.md) on the reviewed records. Report matching answers, completed answers, failures and rate together. State the strongest supported finding, smallest action and how to verify it.
