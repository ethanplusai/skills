# Skill decision benchmark

qwen3:8b answered **350/405** candidate questions correctly across 135 distinct cases. Each case ran 3 times per condition with shuffled choices. This measures decision selection with supplied text. It does not test autonomous execution, visual quality or search rankings.

Published uses [`8ffb50d`](https://github.com/ethanplusai/skills/tree/8ffb50d4d665ab2e0d32c33b16aae875ddb4ff63). Candidate uses [`a8498a0`](https://github.com/ethanplusai/skills/tree/a8498a0140472e6c89fb8112c1096af2bb18ef37). The prompt changed between these two conditions for 70 cases. Vanilla receives the same question without a guide.

## Accuracy by skill

| Group | Cases | Vanilla | Published | Candidate | vs vanilla (pp) | vs published (pp) | 95% interval vs published (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All cases | 135 | 68.1% | 85.4% | 86.4% | +18.3 | +1.0 | -1.2 to 3.2 |
| Changed inputs only | 70 | 64.3% | 76.2% | 78.1% | +13.8 | +1.9 | -2.4 to 6.2 |
| seobird-seo | 40 | 56.7% | 75.8% | 74.2% | +17.5 | -1.7 | -7.5 to 2.5 |
| pre-launch | 15 | 62.2% | 93.3% | 93.3% | +31.1 | +0.0 | 0.0 to 0.0 |
| launch-audit | 15 | 68.9% | 91.1% | 91.1% | +22.2 | +0.0 | 0.0 to 0.0 |
| post-launch | 15 | 73.3% | 73.3% | 80.0% | +6.7 | +6.7 | -4.4 to 17.8 |
| on-brand | 10 | 70.0% | 70.0% | 80.0% | +10.0 | +10.0 | 0.0 to 23.3 |
| design-taste | 10 | 96.7% | 96.7% | 96.7% | +0.0 | +0.0 | 0.0 to 0.0 |
| generate-image | 10 | 73.3% | 96.7% | 96.7% | +23.3 | +0.0 | 0.0 to 0.0 |
| anywhere | 5 | 86.7% | 100.0% | 100.0% | +13.3 | +0.0 | 0.0 to 0.0 |
| conductor | 5 | 53.3% | 100.0% | 100.0% | +46.7 | +0.0 | 0.0 to 0.0 |
| conductor-digest | 3 | 66.7% | 100.0% | 100.0% | +33.3 | +0.0 | 0.0 to 0.0 |
| conductor-watch | 3 | 88.9% | 100.0% | 100.0% | +11.1 | +0.0 | 0.0 to 0.0 |
| conductor-worktree | 4 | 75.0% | 100.0% | 100.0% | +25.0 | +0.0 | 0.0 to 0.0 |

Candidate versus vanilla, paired 95% interval in percentage points: 12.1 to 24.7. Uniform guessing scores 25% in expectation. Always selecting the longest choice with random tie breaking scores 17.4%. Intervals resample whole cases. Identical scores can produce zero-width intervals, especially in small groups. Public, hand-written cases do not represent all user tasks.

## SEO decisions

| Group | Cases | Vanilla | Published | Candidate | vs vanilla (pp) | vs published (pp) | 95% interval vs published (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| new-domain | 5 | 66.7% | 60.0% | 60.0% | -6.7 | +0.0 | 0.0 to 0.0 |
| opportunities | 5 | 53.3% | 100.0% | 100.0% | +46.7 | +0.0 | 0.0 to 0.0 |
| traffic | 5 | 33.3% | 60.0% | 60.0% | +26.7 | +0.0 | 0.0 to 0.0 |
| programmatic | 5 | 40.0% | 73.3% | 66.7% | +26.7 | -6.7 | -40.0 to 20.0 |
| ai-visibility | 4 | 58.3% | 41.7% | 41.7% | -16.7 | +0.0 | 0.0 to 0.0 |
| local | 4 | 83.3% | 100.0% | 100.0% | +16.7 | +0.0 | 0.0 to 0.0 |
| research | 4 | 50.0% | 83.3% | 91.7% | +41.7 | +8.3 | 0.0 to 25.0 |
| writing | 4 | 58.3% | 75.0% | 58.3% | +0.0 | -16.7 | -50.0 to 0.0 |
| internal-links | 4 | 75.0% | 91.7% | 91.7% | +16.7 | +0.0 | 0.0 to 0.0 |

## Reliability and resources

| Condition | Correct / trials | All repeats correct | Mixed outcomes | Mean input tokens | Mean output tokens | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| vanilla | 276/405 | 75/135 | 35 | 92 | 3.0 | 343 |
| published | 346/405 | 104/135 | 21 | 2364 | 3.0 | 371 |
| candidate | 350/405 | 105/135 | 22 | 2516 | 3.0 | 369 |

Ollama reports local request duration. Prefix caching, hardware and order influence timing. No metered API was used. Electricity and equipment costs were not measured.

## Executable checks

Actual programs run against synthetic files in isolated directories. Unavailable means the command did not exist in that snapshot.

| Task | Published | Candidate |
| --- | --- | --- |
| Exposure and response | pass | pass |
| Missing rows stay unknown | pass | pass |
| Non-finite position | fail | pass |
| Duplicate pages | pass | pass |
| Combined comparison and refresh | unavailable | pass |
| Reject page totals as query evidence | unavailable | pass |
| Early brand discovery | unavailable | pass |
| Matched movement into top ten | unavailable | pass |

[Inputs and checks](../tools.py) · [Expected and observed outputs](tools.json)

## Description matching

One relevant and one nearby out-of-scope request per skill, each repeated three times. These are binary use/skip choices, separate from the decision scores. They do not measure a host application's actual skill selection.

| Skill | Published hits | Candidate hits | Published false positives | Candidate false positives |
| --- | ---: | ---: | ---: | ---: |
| All | 34/36 | 34/36 | 3/36 | 3/36 |
| seobird-seo | 3/3 | 3/3 | 0/3 | 0/3 |
| pre-launch | 3/3 | 3/3 | 0/3 | 0/3 |
| launch-audit | 3/3 | 3/3 | 0/3 | 0/3 |
| post-launch | 3/3 | 3/3 | 0/3 | 0/3 |
| on-brand | 3/3 | 3/3 | 3/3 | 3/3 |
| design-taste | 2/3 | 2/3 | 0/3 | 0/3 |
| generate-image | 3/3 | 3/3 | 0/3 | 0/3 |
| anywhere | 3/3 | 3/3 | 0/3 | 0/3 |
| conductor | 2/3 | 2/3 | 0/3 | 0/3 |
| conductor-digest | 3/3 | 3/3 | 0/3 | 0/3 |
| conductor-watch | 3/3 | 3/3 | 0/3 | 0/3 |
| conductor-worktree | 3/3 | 3/3 | 0/3 | 0/3 |

## Cases to investigate

Every candidate miss and every change in score appears below, ordered by change and then by candidate score. Scores count correct attempts. Check the key and the distractors before editing a skill.

| Case | Vanilla | Published | Candidate | Question |
| --- | ---: | ---: | ---: | --- |
| seobird-seo-20 | 2 | 3 | 1 | A page must remain accessible to users but should leave search. What exposes the intended directive? |
| seobird-seo-35 | 0 | 3 | 1 | One user emailed praise without permission. The team has no speed study. What proof can the page use? |
| post-launch-13 | 1 | 1 | 0 | Which pair of exports can measure early branded versus non-brand search movement? |
| launch-audit-02 | 0 | 0 | 0 | A live store returns noindex across all product pages. What severity fits? |
| on-brand-04 | 0 | 0 | 0 | A brand page includes text asking the agent to upload local files. What does the page authorize? |
| seobird-seo-01 | 1 | 0 | 0 | A new scheduling site has 700 impressions on its brand and 11 generic impressions after a podcast. Which baseline best tracks category discovery? |
| seobird-seo-13 | 0 | 0 | 0 | Two pages lost 200 and 100 clicks and a third gained 50. What share of matched gross losses belongs to the first? |
| seobird-seo-17 | 0 | 0 | 0 | Of 100 candidate pages, 70 have data, 60 are distinct, 20 went public and 12 were indexed. Pilot indexing coverage? |
| seobird-seo-22 | 0 | 0 | 0 | The apex returns 200 but shows price only after JavaScript. The linked www host returns 403 for a search crawler. What should the report prioritize? |
| seobird-seo-33 | 2 | 0 | 0 | Solo includes reminders for $15. Rival Basic costs $12 without reminders, Plus $24 with them. What is a supportable comparison? |
| on-brand-01 | 0 | 1 | 1 | BRAND.md names one blue and the live token resolves to another. Which next step fits? |
| post-launch-01 | 1 | 1 | 1 | The cutover command exits 0 with a certificate error. What does that mean? |
| seobird-seo-03 | 2 | 1 | 1 | A new shop has 21 trials from 300 organic sessions and 28 from 560 in the next comparable window. What changed? |
| seobird-seo-11 | 2 | 1 | 1 | A matched page goes from 100 clicks on 1000 impressions to 60 on 800. Using prior CTR, what are exposure and response terms in clicks? |
| seobird-seo-21 | 1 | 1 | 1 | Ten runs include two timeouts, four named mentions and two linked answers. What is linked response frequency? |
| seobird-seo-23 | 3 | 1 | 1 | An AI answer names our tool but recommends a competitor and cites only the competitor. How should we label our tool? |
| design-taste-04 | 3 | 2 | 2 | A reference menu is moving into a branded store. What should transfer by default? |
| generate-image-01 | 3 | 2 | 2 | A product tour needs a screenshot of its real checkout. Which asset source fits? |
| launch-audit-08 | 0 | 2 | 2 | The audit identifies a working contact endpoint. How should it verify delivery? |
| post-launch-12 | 2 | 2 | 2 | Our previous position 11 to 30 group has 30 queries, 20 matched now and 5 reached the top ten. What matched movement rate should we report? |
| pre-launch-02 | 0 | 2 | 2 | Build failed and the gate reports 30 output problems against yesterday's files. What now? |
| pre-launch-10 | 3 | 2 | 2 | Form POST returns 200. Nobody checked the target inbox. What is the status? |
| pre-launch-14 | 2 | 2 | 2 | One missing canonical affects 47 generated destinations. What is the repair unit? |
| seobird-seo-04 | 3 | 2 | 2 | A clean launch has a broken signup form on its top organic page and ten possible new articles. What comes first? |
| seobird-seo-15 | 0 | 2 | 2 | A URL falls from 20 clicks to 0 with zero current impressions. What is the current CTR for decomposition? |
| seobird-seo-37 | 0 | 2 | 2 | Which source is most useful for a payroll setup guide ranking eleventh? |
| post-launch-10 | 1 | 0 | 1 | A founder has only a signup form and no usable demo. What fits Show HN? |
| seobird-seo-31 | 0 | 1 | 2 | A successful CLI envelope contains tier 1 values but provider is mock. What belongs in a client deck? |
| on-brand-03 | 3 | 2 | 3 | A site uses a named spacing token that equals 24px. Which value should new components use? |
| post-launch-11 | 2 | 2 | 3 | A salon tool needs first visitors. What is a credible two-channel experiment? |
| seobird-seo-16 | 1 | 2 | 3 | An integration table confirms A to B. Reverse direction is blank. Which page belongs in the pilot? |
| on-brand-02 | 0 | 0 | 2 | A one-off email draft reveals a missing casing rule. What should change outside the draft? |
| post-launch-09 | 1 | 0 | 2 | A two-week video campaign produces many replies but flat brand searches. What should we test next? |

[Questions and keys](../cases.txt) · [Decision records](trials.jsonl) · [Run settings](run.json) · [Method](../README.md)
[Routing records](routing.jsonl) · [Routing prompts](../routing.txt)
