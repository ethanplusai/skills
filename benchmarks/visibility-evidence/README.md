# Would you publish this recommendation rate?

**No.** In the one-at-a-time trial, Qwen counted all 12 real picks plus two endorsements that never happened. Reporting 14/24 instead of 12/24 would inflate the rate by 8.3 percentage points. Andy counted 19/24. Claude returned a JSON object instead of a boolean once, so its full rate is withheld.

> The editor's pick was Nori. I would use Kelp instead.

Qwen and Andy both credited Nori in the single review. Review agreements too. For Aster, Qwen counted “I cannot recommend it” as a pick. Neither error is a calculation problem.

## Results

Exact requires mention, recommendation and owned link together. Four absent names are decided in code for evidence and single. The explicit column excludes those four in every arm. Times are summed request seconds including startup and concurrent activity. Invalid decisions are separate from false picks and misses.

| Model | Method | Exact /24 | Explicit /20 | False picks | Misses | Invalid | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen 3 8B | Current | 20 | 17 | 1 | 2 | 1 | 16.1 |
| | Evidence | 21 | 17 | 2 | 1 | 0 | 36.3 |
| | Single | 22 | 18 | 2 | 0 | 0 | 8.4 |
| Andy 4 micro | Current | 10 | 8 | 7 | 5 | 2 | 6.5 |
| | Evidence | 7 | 3 | 1 | 0 | 16 | 17.9 |
| | Single | 17 | 13 | 7 | 0 | 0 | 2.0 |
| Claude Opus 5.5 | Current | 23 | 20 | 0 | 0 | 1 | 17.4 |
| | Evidence | 24 | 20 | 0 | 0 | 0 | 18.0 |
| | Single | 23 | 19 | 0 | 0 | 1 | 32.0 |

Only Claude cleared 22/24 in the [frozen comparison](design.md). Current uses the primary question from the [pinned skill](https://github.com/ethanplusai/skills/tree/423dc10699e058fea4b156143595894890f62845/skills/seobird-seo). Evidence requires a literal excerpt. Both use groups of four before filtering. Single is exploratory, added after inspecting early results on these same cases. It changes the wording, batch size and output format together. Single did better for the local models here. Keep quotes for human inspection and avoid making automated quote extraction mandatory across models.

These are synthetic English examples on two local Ollama models with schema constraints and one hosted Claude Code model without them. No independent labels, retries, live search results, paid cost measurement or full agent test. The four absent names include a prefix collision. Only use literal screening for unambiguous names with verified aliases.

## Inspect or replay

[Answers and key](cases.txt) · [Outcomes by ID](scores.json) · [Single prompt](single.txt) · [Evidence prompt](rule.txt)

Run from the repository root with the pinned skill commit available. Verification checks prompt hashes, settings, trial order and the saved scores without calling providers. The second block uses local inference and Claude subscription capacity.

```sh
python3 benchmarks/evidence_score.py --verify
python3 -m unittest discover -s tests/benchmarks
```

```sh
work=$(mktemp -d)
for model in qwen andy claude; do
  python3 benchmarks/evidence_panel.py "$model" "$work"
  python3 benchmarks/single_advice.py "$model" "$work/single"
done
python3 benchmarks/evidence_score.py "$work"
```
