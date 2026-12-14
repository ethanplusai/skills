# Seven focused SEO skills

Each skill can be copied on its own. The [package tests](../../tests/seo/test_specialists.py) run the actual tools against temporary files with isolated home directories. Run `npm run test:skills` for those checks. Python 3.10+, uv and Node 20+ cover the complete suite.

## What the tools did

| Skill | Sample input | Expected result checked in tests |
| --- | --- | --- |
| seo-audit | A relative canonical with a base URL, a Googlebot noindex and an inert template | Resolve the canonical and flag only the active directive |
| programmatic-seo | Five rows with overlapping jobs, reused data and absent fields | One candidate for manual inspection |
| ai-visibility | A competitor gets the recommendation while the target receives the link | One mention, no endorsement, one link. Reject conflicting reviews |
| search-console | An eight-word comparison with average position eight | A single row with three tags |
| traffic-recovery | Two losses, one gain and a missing URL | Attribute 75% of gross matched losses to the top page |
| first-traffic | One of ten tracked queries remains visible and moves to eighth | Report 10% coverage and one observed move |
| keyword-research | A keyword request with no credentials or cached volume | Report missing data without inventing a volume |

## Did the instructions change a decision?

One synthetic choice per skill, one run per condition. The same author wrote the tasks and guides. Conditions alternate order. The guided prompt includes SKILL.md only. Scoring requires a correct option and a nonempty explanation. It does not judge explanation quality, tool use, routing, rankings or traffic.

| Model | Without | With | What changed |
| --- | ---: | ---: | --- |
| Claude Opus 5.5 | 7/7 | 7/7 | No observed gain |
| Qwen 3 8B | 5/7 | 6/7 | Fixed reverse integration and missing volume decisions. Regressed on recommendation attribution |
| Andy 4 micro | 1/7 | 3/7 | Out of domain. Always chose A when parsed. Invalid responses fail |

Andy is configured as a Minecraft assistant in the local model metadata. Some responses discuss inventory and crafting. Exclude this model from any general SEO performance claims. Its raw trials remain available for auditing. Claude Code used its hosted defaults. Ollama constrained the two local responses to a schema. Compare within each model. The pilot cannot establish that the guides improve general performance.

[Tasks and keys](tasks.json) · [Claude](claude.jsonl) · [Qwen](qwen.jsonl) · [Andy](andy.jsonl)

From this revision, replay without inference and inspect failed decisions with the first command. The second block runs fresh trials with local model weights and Claude subscription capacity.

```sh
python3 benchmarks/seo_family.py benchmarks/seo-family
```

```sh
work=$(mktemp -d)
for model in qwen andy claude; do
  python3 benchmarks/seo_family.py "$work" --run "$model"
done
python3 benchmarks/seo_family.py "$work"
```
