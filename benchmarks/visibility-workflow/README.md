# AI visibility from answer transcripts

The [frozen protocol](design.md) requires 65 of 72 exact decisions. Each decision needs the correct mention, recommendation and owned link. The previous workflow asks for two booleans. The revision asks for a list of recommended names and checks literal mentions in code. Both use the installed calculator for links and rates.

| Workflow | Exact | Mention | Recommendation | Link | Exact panels |
| --- | ---: | ---: | ---: | ---: | ---: |
| [previous](https://github.com/ethanplusai/skills/tree/117cc6c90375d9d439fe6d5a7b87f4382e3fce40) | 45/72 (62.5%) | 54/72 (75.0%) | 63/72 (87.5%) | 72/72 (100.0%) | 45/72 |
| [revised](https://github.com/ethanplusai/skills/tree/a0850d3c98d713c5977fae89e07017d9b168a685) | 37/72 (51.4%) | 59/72 (81.9%) | 37/72 (51.4%) | 59/72 (81.9%) | 37/72 |

Each panel checks all counts and rates for one brand and seed, including one timeout and a companion panel with no answers. Invalid model output fails the decision and its panel. Each target occurs once, so panel checks reuse the decision evidence. Multi-answer arithmetic has separate package tests.

These synthetic examples use explicit English names and pre-resolved destinations. One author prepared the cases and guide. Three seeds per case do not create 72 independent examples. The [70% multiple-choice result](../visibility-v3/README.md) measures a different task. No live search traffic was sampled.

## Decisions by case

Bits indicate named, recommended and linked in that order. Each column shows three runs. A question mark means the response was invalid.

| Case | Brand | Expected | Previous | Revised |
| --- | --- | --- | --- | --- |
| 1 | Arden | 110 | 110 / 110 / 110 | 110 / 110 / 110 |
| 2 | Solace | 101 | 101 / 101 / 101 | 111 / 111 / 111 |
| 3 | Taro | 100 | 100 / 100 / 100 | 110 / 110 / 110 |
| 4 | Elm | 111 | 111 / 111 / 111 | 111 / 111 / 111 |
| 5 | Grove | 110 | 100 / 100 / 100 | 110 / 110 / 110 |
| 6 | Juno | 111 | 111 / 111 / 111 | 111 / 111 / 111 |
| 7 | Canto | 101 | 101 / 101 / 101 | 111 / 111 / 111 |
| 8 | Vesta | 000 | 100 / 100 / 100 | 000 / ??? / 000 |
| 9 | Fenn | 000 | 100 / 100 / 100 | ??? / ??? / ??? |
| 10 | Lumo | 001 | 101 / 101 / 101 | ??? / ??? / ??? |
| 11 | Rook | 111 | 111 / 111 / 111 | 111 / 111 / 111 |
| 12 | Sable | 101 | 101 / 101 / 101 | 101 / 101 / 111 |
| 13 | Keel | 100 | 100 / 100 / 100 | 110 / 110 / 110 |
| 14 | Pico | 100 | 100 / 100 / 100 | 110 / 110 / 110 |
| 15 | Mira | 110 | 110 / 110 / 110 | 110 / 110 / 110 |
| 16 | Oriel | 110 | 100 / 100 / 100 | 110 / 110 / 110 |
| 17 | Dune | 111 | 111 / 111 / 111 | 111 / 111 / 111 |
| 18 | Vero | 101 | 101 / 101 / 101 | 111 / 111 / 111 |
| 19 | Quill | 101 | 101 / 101 / 101 | 111 / 111 / 111 |
| 20 | Brio | 001 | 101 / 101 / 101 | 001 / 001 / 001 |
| 21 | Luna | 110 | 110 / 110 / 110 | 110 / 110 / 110 |
| 22 | Aster | 111 | 101 / 101 / 101 | 111 / 111 / 111 |
| 23 | Maven | 000 | 100 / 100 / 100 | ??? / ??? / ??? |
| 24 | Delta | 000 | 100 / 100 / 100 | ??? / ??? / ??? |

[Cases](cases.txt) · [Settings](run.json) · [Raw responses](trials.jsonl) · [Scored data](scores.json)

## Reproduce

Fetch both pinned skills commits. Replay the saved responses offline, or run a fresh comparison using the [local setup](../README.md).

```sh
python3 benchmarks/attribution.py --verify benchmarks/visibility-workflow
work=$(mktemp -d)
python3 benchmarks/attribution.py --collect "$work"
```
