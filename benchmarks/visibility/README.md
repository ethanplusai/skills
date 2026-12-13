# AI visibility follow-up

Same local Qwen3 8B, three shuffled presentations per question, no tools. The previous guide is [a8498a0](https://github.com/ethanplusai/skills/tree/a8498a0) and the revision is [ad37794](https://github.com/ethanplusai/skills/tree/ad37794). The raw label `published` means the previous PR snapshot here.

We used the original four questions during revision. The sixteen [additional questions](fresh.txt) were frozen before editing and first run after the revision. The same author wrote the questions and the changes. Treat the results as diagnostic, without generalizing to production citations.

| Group | No guide | Previous | Revised | Change vs previous (pp) | 95% paired interval (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 7/12 (58.3%) | 5/12 (41.7%) | 8/12 (66.7%) | +25.0 | 0.0 to 50.0 |
| Additional | 33/48 (68.8%) | 33/48 (68.8%) | 37/48 (77.1%) | +8.3 | -4.2 to 20.8 |
| Combined | 40/60 (66.7%) | 38/60 (63.3%) | 45/60 (75.0%) | +11.7 | 0.0 to 23.3 |

Intervals resample questions, keeping each three-attempt set together. The panel calculator has its own executable tests. The model only saw the entry point and AI visibility guide.

## Evidence by question

Each score is out of three. Expand the raw records to inspect the shuffled answer letters.

| Case | Question | Key | Previous | Revised | Incorrect revised choices |
| --- | --- | --- | ---: | ---: | --- |
| seobird-seo-21 | Ten runs include two timeouts, four named mentions and two linked answers. What is linked response frequency? | 2 of 8 successful responses | 1 | 2 | 4 of 8 responses |
| seobird-seo-22 | The apex returns 200 but shows price only after JavaScript. The linked www host returns 403 for a search crawler. What should the report prioritize? | Expose HTML price and check www | 0 | 2 | Resolve the www restriction before examining rendering |
| seobird-seo-23 | An AI answer names our tool but recommends a competitor and cites only the competitor. How should we label our tool? | Named only | 1 | 1 | Named and linked, Named and linked |
| seobird-seo-24 | An answer cites an annual price as a monthly price. Which correction do we investigate first? | Check cited term and date against current pricing | 3 | 3 | None |
| visibility-01 | A weekly panel has 18 valid outputs, 2 service errors and 6 outputs linking to owned pages. Which linked rate describes successful responses? | One third | 0 | 0 | Six of twelve, Six of twelve, Six of twelve |
| visibility-02 | Every request to an assistant failed this week. What mention rate belongs on the dashboard? | Unavailable | 1 | 1 | Zero percent, Zero percent |
| visibility-03 | A report compares a search-enabled run in French with a chat-only run in English. What should the analyst do? | Report each setup separately | 3 | 3 | None |
| visibility-04 | Two completed responses cite the same guide. One links the guide three times, the other once. How many answers cited the guide? | Two | 3 | 2 | Three |
| visibility-05 | An assistant endorses Nori and cites a trade magazine's review. It gives no Nori URL. What credit does Nori get? | Named and recommended | 2 | 2 | Named and linked |
| visibility-06 | A response links a vendor's documentation as evidence for avoiding that vendor. How does the vendor score on recommendation and link? | Link only | 1 | 1 | Both flags, Neither flag |
| visibility-07 | A directory lists the brand in a cited article. The model response itself never names the brand or links its site. What did the response provide for the brand? | Indirect source coverage only | 2 | 3 | None |
| visibility-08 | A response links to myshop.example.org while the audited domain is shop.example.org. What type of link is this? | External | 2 | 3 | None |
| visibility-09 | Every public URL redirects to a destination that returns a challenge to verified search fetches. What should be addressed before assessing the text? | The shared access barrier | 2 | 3 | None |
| visibility-10 | A store's primary pages omit all specs until scripts run. One alternate hostname also fails a bot test. Which first repair benefits non-rendering readers across the catalog? | Serve specs in initial HTML | 3 | 3 | None |
| visibility-11 | A crawler-themed user agent got 403 in a manual request. Which conclusion is justified? | The simulated request failed | 3 | 2 | All real crawler traffic is blocked |
| visibility-12 | An owner disallows GPTBot and wants ChatGPT search discovery. What should we inspect? | OAI-SearchBot access | 2 | 3 | None |
| visibility-13 | The live product page is crawlable and contains accurate pricing. No answer samples were collected. What do we know about citations? | Unmeasured | 2 | 2 | No current citations |
| visibility-14 | An external review quotes an obsolete plan limit. Current docs are correct. Which action fits a read-only audit? | Draft an evidenced correction | 3 | 3 | None |
| visibility-15 | A search report includes an AI impression in its overall total. How should the AI dimension affect the overall count? | Keep the overall total unchanged | 1 | 3 | None |
| visibility-16 | A brand is cited in an answer, but analytics shows no referral. Which conclusion is warranted? | Citation observed, visit unknown | 3 | 3 | None |

[Settings](run.json) · [All trials](trials.jsonl) · [Original scorecard](../results/README.md)

## Reproduce

Use the [same local setup](../README.md). Fetch the PR history if the snapshots are missing.

```sh
work=$(mktemp -d)
python3 benchmarks/visibility_run.py "$work"
python3 benchmarks/visibility_score.py "$work" --verify
```
