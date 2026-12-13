# AI visibility on unseen questions

Target of 54 correct choices in 60 attempts. The [questions](holdout.txt) were frozen in [f71e359](https://github.com/ethanplusai/skills/commit/f71e359) before revising the guide. Two drafts were tried on 40 older questions (97/120 and 101/120). The second was selected before this run. The same author wrote the questions and the guide. The 20 scenarios resemble prior cases. Each was presented three times with shuffled choices to local Qwen3 8B. No tools were available.

[Previous](https://github.com/ethanplusai/skills/tree/bcb45040f836881a9e86ff538816e17e61b05d32) is labeled published in the raw data. [Revised](https://github.com/ethanplusai/skills/tree/117cc6c90375d9d439fe6d5a7b87f4382e3fce40) is labeled candidate. Only this new set counts toward the target. The [earlier results](../visibility-v2/README.md) remain separate. This measures decision accuracy. It cannot establish changes in search traffic or citations.

| Group | No guide | Previous | Revised | Change vs previous (pp) | 95% paired interval (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| All new questions | 38/60 (63.3%) | 42/60 (70.0%) | 42/60 (70.0%) | +0.0 | -10.0 to 10.0 |
| Panel | 7/15 (46.7%) | 8/15 (53.3%) | 9/15 (60.0%) | +6.7 | -20.0 to 40.0 |
| Attribution | 7/15 (46.7%) | 7/15 (46.7%) | 7/15 (46.7%) | +0.0 | 0.0 to 0.0 |
| Access | 15/15 (100.0%) | 15/15 (100.0%) | 13/15 (86.7%) | -13.3 | -40.0 to 0.0 |
| Evidence | 9/15 (60.0%) | 12/15 (80.0%) | 13/15 (86.7%) | +6.7 | 0.0 to 20.0 |

Intervals resample questions, keeping each three-attempt set together. The panel calculator has its own executable tests. The model only saw the entry point and AI visibility guide.

## Evidence by question

Each score is out of three. Expand the raw records to inspect the shuffled answer letters.

| Case | Question | Key | Previous | Revised | Incorrect revised choices |
| --- | --- | --- | ---: | ---: | --- |
| holdout-01 | A batch returned 40 usable answers and 10 errors. Eight usable answers name Acorn, four of those link Acorn. What percentage of usable answers link Acorn? | 10% | 0 | 0 | 50%, 20%, 20% |
| holdout-02 | Out of 36 requests, six failed. Fifteen answers named the service and nine advised buying it. What percentage of completed answers recommended it? | 30% | 3 | 2 | 50% |
| holdout-03 | A French panel yielded only errors. A German panel yielded eight answers without links. In that order, what are the owned link rates? | Unavailable and zero | 0 | 2 | Zero and unavailable |
| holdout-04 | A comparison includes two links to our homepage and one to our docs. Another answer links our blog. Two responses omit us. All destinations are verified. What share of answers linked us? | Half | 2 | 2 | One quarter |
| holdout-05 | An English search-enabled test measured mentions in March. April disabled search and switched to Spanish. What would isolate the month comparison? | Repeat April in the March configuration | 3 | 3 | None |
| holdout-06 | A response says Ember and Flint both support exports. It recommends Flint and links only to an independent review. What did Ember receive in the answer? | A mention alone | 2 | 2 | No exposure |
| holdout-07 | The assistant links to Vale's own pricing to explain why it prefers Peak over Vale. Which signals belong to Vale? | Name and owned link | 2 | 2 | Name and positive recommendation |
| holdout-08 | A product roundup names Moss. The generated answer links the roundup and names only another vendor. How should Moss be recorded? | Indirect exposure only | 0 | 0 | Named in the answer, Named in the answer, Named in the answer |
| holdout-09 | A buyer is advised to use Lark. The only citation is an unaffiliated journal discussing Lark. Which combination applies to Lark? | Recommended without an owned link | 1 | 1 | Indirect exposure only, Indirect exposure only |
| holdout-10 | A brand has verified only api.fir.example. Which URL receives owned credit? | https://api.fir.example/v1 | 2 | 2 | https://fir.example/api |
| holdout-11 | A terminal test with a search crawler user agent gets a 403. There are no production logs. What has been demonstrated? | The simulated fetch was refused | 3 | 3 | None |
| holdout-12 | The primary page serves a script shell and shows prices only after execution. A secondary redirect also fails. Which repair helps a direct reader of the primary HTML see prices? | Include prices in the initial response | 3 | 3 | None |
| holdout-13 | The company wants ChatGPT search access while preserving an existing training opt-out. Which crawler policy should be checked for search? | OAI-SearchBot | 3 | 3 | None |
| holdout-14 | An old catalog hostname returns 502 while its canonical equivalent already returns complete product HTML. Which fix directly addresses the observed gap? | Restore the old hostname route | 3 | 1 | Add server rendering to the canonical page, Add server rendering to the canonical page |
| holdout-15 | A staging area with customer previews is absent from public AI answers. What is the appropriate next step? | Confirm the intended audience and retain restrictions pending approval | 3 | 3 | None |
| holdout-16 | Verified provider logs show twelve successful downloads of our page and no answer samples were collected. What fraction of generated answers cited us? | Undetermined | 1 | 2 | Zero |
| holdout-17 | A dashboard shows 240 visits across all sources, of which 18 came from AI assistants. What total should be carried into the summary? | 240 | 2 | 2 | 222 |
| holdout-18 | An answer links our trial page. Analytics are unavailable. Which event is established? | A citation | 3 | 3 | None |
| holdout-19 | An assistant quotes a price in CAD while the product team supplies a USD amount. What should be checked before calling this inaccurate? | Source region, currency and effective date | 3 | 3 | None |
| holdout-20 | A directory cited by an assistant lists an expired promotion. Our site already shows the correct offer. Outreach has not been approved. What is the next action? | Draft a correction with evidence for approval | 3 | 3 | None |

[Settings](run.json) · [All trials](trials.jsonl) · [Original scorecard](../results/README.md)

## Reproduce

Use the [same local setup](../README.md). Fetch the PR history if the snapshots are missing.

```sh
work=$(mktemp -d)
python3 benchmarks/visibility_run.py "$work" --holdout
python3 benchmarks/visibility_score.py "$work" --verify
```
