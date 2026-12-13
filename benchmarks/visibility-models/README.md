# AI visibility across models

One pass on 32 synthetic answers per model and condition. The target is 29/32 exact for each model. All arms use the same calculator for literal names, link ownership and rates. The basic arm only asks whether the assistant recommends the target. The [previous](https://github.com/ethanplusai/skills/tree/720646e10895ce055812275e8c959db21419a47a) and [revised](https://github.com/ethanplusai/skills/tree/0a01f624644670c09e907517907440a1e8812203) arms add their respective advice instructions.

| Model | Advice instructions | Exact triples | Real picks found | False picks | Invalid | Non-exact case IDs |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| qwen3:8b | basic | 24/32 (75.0%) | 15/16 | 4 | 3 | 4, 5, 9, 12, 14, 18, 21, 28 |
| qwen3:8b | previous | 28/32 (87.5%) | 13/16 | 1 | 0 | 1, 16, 18, 28 |
| qwen3:8b | revised | 28/32 (87.5%) | 16/16 | 3 | 1 | 4, 9, 14, 18 |
| sweaterdog/andy-4:micro-q8_0 | basic | 16/32 (50.0%) | 16/16 | 10 | 6 | 2, 4, 5, 7, 9, 11, 12, 14, 18, 19, 21, 24, 25, 26, 31, 32 |
| sweaterdog/andy-4:micro-q8_0 | previous | 17/32 (53.1%) | 13/16 | 7 | 5 | 3, 6, 8, 9, 11, 12, 14, 18, 19, 21, 24, 25, 26, 31, 32 |
| sweaterdog/andy-4:micro-q8_0 | revised | 16/32 (50.0%) | 14/16 | 9 | 5 | 2, 4, 5, 7, 9, 11, 12, 14, 19, 20, 21, 22, 25, 26, 31, 32 |
| claude-opus-5-5 | basic | 32/32 (100.0%) | 16/16 | 0 | 0 | None |
| claude-opus-5-5 | previous | 32/32 (100.0%) | 16/16 | 0 | 0 | None |
| claude-opus-5-5 | revised | 32/32 (100.0%) | 16/16 | 0 | 0 | None |

## Reported recommendation rates

Each brand has eight answers and one timeout. One wrong decision shifts the rate by 12.5 percentage points. Incomplete panels are withheld.

| Model | Instructions | Bento | Linden | Merit | Trellis |
| --- | --- | ---: | ---: | ---: | ---: |
| Key | Reviewed | 50.0% | 50.0% | 50.0% | 50.0% |
| qwen3:8b | basic | 62.5% | Withheld | Withheld | Withheld |
| qwen3:8b | previous | 50.0% | 37.5% | 37.5% | 50.0% |
| qwen3:8b | revised | 62.5% | 62.5% | 50.0% | Withheld |
| sweaterdog/andy-4:micro-q8_0 | basic | Withheld | Withheld | Withheld | Withheld |
| sweaterdog/andy-4:micro-q8_0 | previous | Withheld | Withheld | Withheld | Withheld |
| sweaterdog/andy-4:micro-q8_0 | revised | 75.0% | Withheld | Withheld | Withheld |
| claude-opus-5-5 | basic | 50.0% | 50.0% | 50.0% | 50.0% |
| claude-opus-5-5 | previous | 50.0% | 50.0% | 50.0% | 50.0% |
| claude-opus-5-5 | revised | 50.0% | 50.0% | 50.0% | 50.0% |

## Exploratory second review

After seeing the results we tested a review rule using the same outputs. Flag any disagreement or invalid result between previous and revised. The [skill](https://github.com/ethanplusai/skills/tree/874d66e) retains the previous question first. A shared error still needs human review. No human corrections are counted.

| Model | Flagged for review | Previous errors caught | Errors outside queue |
| --- | ---: | ---: | ---: |
| qwen3:8b | 6/32 | 3 of 4 | 1 |
| sweaterdog/andy-4:micro-q8_0 | 15/32 | 9 of 15 | 6 |
| claude-opus-5-5 | 0/32 | 0 of 0 | 0 |

## Interpretation and replay

A decision requires correct mention, positive advice and owned link. Invalid decisions include picks absent from the prose. The two local models use Ollama with constrained JSON. Claude Code uses the authenticated default model with tools disabled and its own sampling defaults. Compare conditions within each model. The same author wrote cases and instructions. This isolates one classification step and does not measure live search visibility or general SEO performance.

[Protocol](design.md) · [Cases](cases.txt) · [Qwen](qwen.jsonl) · [Andy](andy.jsonl) · [Claude](claude.jsonl) · [Scores](scores.json)

Fetch the two commit snapshots, then replay without inference. For fresh inference use a new directory. Claude uses subscription capacity.

```sh
python3 benchmarks/model_score.py --verify benchmarks/visibility-models
work=$(mktemp -d)
for provider in qwen andy claude; do python3 benchmarks/model_panel.py "$provider" "$work"; done
python3 benchmarks/model_score.py "$work"
```
