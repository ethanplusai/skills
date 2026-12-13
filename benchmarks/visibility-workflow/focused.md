# Target-specific advice review

The initial paired test dropped from 45/72 to 37/72 when the model listed all positive picks. The [original report](README.md) includes failures. We then asked the [same local model](run.json) one [boolean question](../focused.py) per target and passed the resulting pick or empty list to the pinned revised calculator. No human corrections were applied.

| Set | Exact triples | Exact panels | Interpretation |
| --- | ---: | ---: | --- |
| [Exploratory](focused.jsonl) | 63/72 (87.5%) | 63/72 | Cases already seen |
| [Fresh](fresh.jsonl) | 48/60 (80%) | 48/60 | Below the 54/60 threshold |

The [20 new decisions](fresh.txt) were fixed in b45b7e0 before the fresh run. The model missed cases 1, 5, 6 and 12 in all three repetitions. It missed positive advice in a price comparison, two sides of a joint recommendation and a shortlist. Each panel contains one successful response plus a timeout and checks an additional all-failed cohort. The panel scores reuse the same evidence. We added manual review guidance afterward. Its effect is unmeasured.

The fresh run had no comparison arm. These synthetic English cases share an author and some responses. The scores do not estimate real traffic, citation rates or changes to the multiple-choice benchmark.

[All scored outcomes](focused-scores.json) · [Protocol](design.md)

Replay locally with the pinned Git history. Use a fresh directory for new inference.

```sh
python3 benchmarks/focused.py benchmarks/visibility-workflow --verify
python3 benchmarks/focused.py "$(mktemp -d)" --collect
```
