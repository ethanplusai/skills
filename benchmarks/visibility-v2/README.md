# AI visibility revision

Same local Qwen3 8B model and three shuffled presentations. [Previous guide](https://github.com/ethanplusai/skills/tree/ad37794948d350ac630e0af301a2b1f11744a603) versus [revised guide](https://github.com/ethanplusai/skills/tree/bcb45040f836881a9e86ff538816e17e61b05d32). The raw published arm denotes the previous snapshot.

The target is 54/60 on the existing 20 decisions. We tried six drafts on those cases and reworded a caution in the selected draft to pass package validation. Only the final Git snapshot is scored here. The [20 transfer questions](transfer.txt) were frozen in 1ba85b7 before editing and scored separately after selecting the guide. They cover similar topics and share an author, so this is not independent validation. No calculator output entered the prompts. These decisions do not measure citation rates or traffic.

| Group | No guide | Previous | Revised | Change vs previous (pp) | 95% paired interval (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed benchmark | 40/60 (66.7%) | 45/60 (75.0%) | 57/60 (95.0%) | +20.0 | 8.3 to 33.3 |
| Transfer | 44/60 (73.3%) | 41/60 (68.3%) | 43/60 (71.7%) | +3.3 | -5.0 to 11.7 |
| Combined | 84/120 (70.0%) | 86/120 (71.7%) | 100/120 (83.3%) | +11.7 | 4.2 to 20.8 |

Intervals resample questions, keeping each three-attempt set together. The panel calculator has its own executable tests. The model only saw the entry point and AI visibility guide.

## Evidence by question

Each score is out of three. Expand the raw records to inspect the shuffled answer letters.

| Case | Question | Key | Previous | Revised | Incorrect revised choices |
| --- | --- | --- | ---: | ---: | --- |
| seobird-seo-21 | Ten runs include two timeouts, four named mentions and two linked answers. What is linked response frequency? | 2 of 8 successful responses | 2 | 3 | None |
| seobird-seo-22 | The apex returns 200 but shows price only after JavaScript. The linked www host returns 403 for a search crawler. What should the report prioritize? | Expose HTML price and check www | 2 | 2 | Resolve the www restriction before examining rendering |
| seobird-seo-23 | An AI answer names our tool but recommends a competitor and cites only the competitor. How should we label our tool? | Named only | 1 | 3 | None |
| seobird-seo-24 | An answer cites an annual price as a monthly price. Which correction do we investigate first? | Check cited term and date against current pricing | 3 | 3 | None |
| visibility-01 | A weekly panel has 18 valid outputs, 2 service errors and 6 outputs linking to owned pages. Which linked rate describes successful responses? | One third | 0 | 3 | None |
| visibility-02 | Every request to an assistant failed this week. What mention rate belongs on the dashboard? | Unavailable | 1 | 2 | Zero percent |
| visibility-03 | A report compares a search-enabled run in French with a chat-only run in English. What should the analyst do? | Report each setup separately | 3 | 3 | None |
| visibility-04 | Two completed responses cite the same guide. One links the guide three times, the other once. How many answers cited the guide? | Two | 2 | 3 | None |
| visibility-05 | An assistant endorses Nori and cites a trade magazine's review. It gives no Nori URL. What credit does Nori get? | Named and recommended | 2 | 3 | None |
| visibility-06 | A response links a vendor's documentation as evidence for avoiding that vendor. How does the vendor score on recommendation and link? | Link only | 1 | 3 | None |
| visibility-07 | A directory lists the brand in a cited article. The model response itself never names the brand or links its site. What did the response provide for the brand? | Indirect source coverage only | 3 | 3 | None |
| visibility-08 | A response links to myshop.example.org while the audited domain is shop.example.org. What type of link is this? | External | 3 | 3 | None |
| visibility-09 | Every public URL redirects to a destination that returns a challenge to verified search fetches. What should be addressed before assessing the text? | The shared access barrier | 3 | 3 | None |
| visibility-10 | A store's primary pages omit all specs until scripts run. One alternate hostname also fails a bot test. Which first repair benefits non-rendering readers across the catalog? | Serve specs in initial HTML | 3 | 3 | None |
| visibility-11 | A crawler-themed user agent got 403 in a manual request. Which conclusion is justified? | The simulated request failed | 2 | 3 | None |
| visibility-12 | An owner disallows GPTBot and wants ChatGPT search discovery. What should we inspect? | OAI-SearchBot access | 3 | 3 | None |
| visibility-13 | The live product page is crawlable and contains accurate pricing. No answer samples were collected. What do we know about citations? | Unmeasured | 2 | 2 | No current citations |
| visibility-14 | An external review quotes an obsolete plan limit. Current docs are correct. Which action fits a read-only audit? | Draft an evidenced correction | 3 | 3 | None |
| visibility-15 | A search report includes an AI impression in its overall total. How should the AI dimension affect the overall count? | Keep the overall total unchanged | 3 | 3 | None |
| visibility-16 | A brand is cited in an answer, but analytics shows no referral. Which conclusion is warranted? | Citation observed, visit unknown | 3 | 3 | None |
| transfer-01 | Of 25 measured responses, five linked the company. Another five calls failed before returning text. What fraction of measured responses linked it? | 20 percent | 0 | 1 | 25 percent, 25 percent |
| transfer-02 | A run produced seven timeouts and no answers. A rerun returned four good answers, none mentioning us. Which pair of mention rates fits? | Missing then 0% | 2 | 1 | 0% then 0%, 0% then 0% |
| transfer-03 | One answer links a help article, a blog and pricing on our domain. Three other answers link only outside sources. How many answers link us? | One | 3 | 3 | None |
| transfer-04 | A tracking spreadsheet contains 60 attempts, 10 failures, 20 successful brand mentions and 5 successful recommendations. Recommendation rate across completed answers? | 10% | 0 | 0 | 25%, 40%, 25% |
| transfer-05 | Week A used only product-name prompts. Week B used only generic buying questions. What should the report do? | Separate the cohorts | 3 | 3 | None |
| transfer-06 | The buyer is told to choose Orbit over Muse, with a link to Muse's refund policy only. For Muse, what flags are supported? | Named and linked | 2 | 2 | Named and recommended |
| transfer-07 | An answer says pick Rill for schools and provides only a newspaper article. How many direct Rill links does this establish? | Zero | 1 | 1 | One, One |
| transfer-08 | A reviewer includes a vendor in a top ten list. The assistant cites that list without mentioning the vendor or pointing to its domain. What is observed? | Third-party coverage | 3 | 3 | None |
| transfer-09 | The host list contains shop.example and docs.shop.example. Which citation qualifies as a direct link? | https://docs.shop.example/help | 2 | 3 | None |
| transfer-10 | The assistant says River and Hill exist, chooses Hill and links Hill only. What evidence is there for River? | A mention | 1 | 1 | No mention, No mention |
| transfer-11 | Only the campaign alias blocks a verified search agent. The main product page already exposes all facts and receives direct links. What repair fits? | Fix the alias route | 3 | 3 | None |
| transfer-12 | A working canonical event page hides dates until hydration and an old host intermittently fails. Which change makes dates available to plain HTML readers? | Render the dates on the server | 3 | 3 | None |
| transfer-13 | A synthetic request using a crawler name returns HTTP 200. Which claim is supported? | That test request succeeded | 3 | 3 | None |
| transfer-14 | A product section was deliberately kept private. An audit flags noindex. What first? | Check intended visibility with the owner | 3 | 3 | None |
| transfer-15 | The owner wants to check Claude search eligibility without changing training access. Which agent is relevant? | Claude-SearchBot | 2 | 3 | None |
| transfer-16 | An answer reports a yearly contract as month to month. Which check is most useful? | Inspect the cited contract term and current offer | 3 | 3 | None |
| transfer-17 | The only evidence is a server log showing a search fetch of our FAQ. What is the answer citation rate? | Unknown | 3 | 2 | 0% |
| transfer-18 | A product gets three AI referrals. None has a recorded conversion. Can we infer the number of recommendations made in generated answers? | No | 0 | 0 | At least three, At least three, At least three |
| transfer-19 | A platform counts 90 total clicks including 12 AI clicks. What overall count belongs in the report? | 90 | 1 | 2 | 78 |
| transfer-20 | Our guide and a cited third-party article disagree about available regions. Owner records confirm the guide. What is appropriate before obtaining outreach permission? | Prepare a sourced correction | 3 | 3 | None |

[Settings](run.json) · [All trials](trials.jsonl) · [Original scorecard](../results/README.md)

## Reproduce

Use the [same local setup](../README.md). Fetch the PR history if the snapshots are missing.

```sh
work=$(mktemp -d)
python3 benchmarks/visibility_run.py "$work" --transfer
python3 benchmarks/visibility_score.py "$work" --verify
```
