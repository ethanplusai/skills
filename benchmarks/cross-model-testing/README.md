# Cross-model testing pilot

Each model answered the [same 12 decisions](cases.txt) in two fresh sessions. The baseline ran first. The candidate adds only the [skill instructions](https://github.com/ethanplusai/skills/tree/60b3665e05f0ff86f06e399367f9e1fe806ac4e8/skills/cross-model-testing). The installed offline scorer compared both arms.

| Model | Baseline | With skill | Gains (case IDs) | Regressions (case IDs) | Batch ms before / after |
| --- | ---: | ---: | --- | --- | --- |
| qwen3:8b | 11/12 | 12/12 | 5 | None | 11546 / 9158 |
| sweaterdog/andy-4:micro-q8_0 | 4/12 | 4/12 | None | None | 4044 / 2319 |
| claude-opus-5-5 | 12/12 | 12/12 | None | None | 1675 / 1813 |

sweaterdog/andy-4:micro-q8_0 returned the same choice for every case in both arms. Check for response bias.

One synthetic batch per arm gives limited evidence. Startup and model loading affect elapsed times. Claude used its hosted defaults and the local models used constrained JSON. Costs were not measured. Compare within each model. This quiz cannot show whether an agent actually runs a fair evaluation. Separate [scorer tests](../../tests/benchmarks/test_cross_model.py) exercise the executable workflow.

[Design](design.md) · [Claude](claude.jsonl) · [Andy](andy.jsonl) · [Qwen](qwen.jsonl) · [Grades](trials.jsonl) · [Scores](scores.json)

Replay the saved outcomes with no provider calls. Verify prompts with the pinned Git snapshot available.

```sh
python3 skills/cross-model-testing/scripts/score.py benchmarks/cross-model-testing/{plan.json,trials.jsonl}
python3 benchmarks/skill_pilot.py verify benchmarks/cross-model-testing
```

To run again with the same installed models and authenticated Claude default, use a fresh folder. This consumes provider capacity.

```sh
work=$(mktemp -d)
for model in qwen andy claude; do python3 benchmarks/skill_pilot.py "$model" "$work"; done
python3 benchmarks/skill_pilot.py score "$work"
```
