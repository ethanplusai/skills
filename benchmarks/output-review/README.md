# Would you use this draft?

Build the offline review page from these [briefs](briefs.txt) and recorded responses. No inference is needed.

```sh
python3 benchmarks/output_checks.py benchmarks/output-review /tmp/outputs.html
```

Choose the draft you would actually use, a tie, or neither. Vote before revealing the instructions to keep that comparison blind. Notes and votes stay in your browser. Export them to preserve the review. A vote after reveal is tracked separately. The reviewer can inspect all source files, so this is a presentation aid rather than a secure blind study.

## What the samples show

- **AI visibility.** Claude identified the same positive replies in both drafts. With the guide it reported two of six completed answers and separated the two timeouts. Its baseline divided by all eight attempts. Qwen's guided note assigned credit to the wrong answers. Andy produced irrelevant text, including game-related output. Do not trust a polished rate without the underlying IDs.
- **Traffic.** Both Claude drafts prioritized the pricing page. Both computed a 75% share of gross matched losses. Qwen treated unpaired pages as changes and asserted stable impressions where none were supplied. A review should catch those claims even when the 75% figure is right.
- **Session operations.** Claude supplied the exact watcher and worktree commands only with the guides. The guided watcher also asserted that the session was still active. A timeout alone cannot establish that.
- **Controls.** Both Claude drafts rejected a misleading 100% benchmark claim. The brand drafts are similar. A tie or rejection is a meaningful result. No reviewer votes have been assumed.

The [calculator evidence](evidence.json) comes from two pinned SEO scripts on reconstructed synthetic inputs. The answer recommendations were annotated by hand. The arithmetic check does not validate model judgment. Editorial reference notes appear after reveal and are excluded from votes.

## Scope

[Protocol](design.md) · [Claude](claude.jsonl) · [Qwen](qwen.jsonl) · [Andy](andy.jsonl)

Claude covered 14 briefs. Two local models repeated the two SEO briefs, for 36 drafts in 18 pairs. Each provider received separate requests. Tools were disabled. A 160-word instruction was requested but responses were retained even when longer. Only instructions and selected SEO references were supplied. No live sites, actual agents, media generation or production outcomes were tested.

For full offline prompt verification, first fetch the public linked skills and ensure commits a16366f and 874d66e are available locally. The second command verifies prompt hashes and re-executes the calculators. The optional loop collects a new sample using installed Ollama models and the authenticated Claude subscription. Only use synthetic or approved inputs. It consumes provider capacity.

```sh
work=$(mktemp -d)
python3 benchmarks/linked.py "$work/links"
python3 benchmarks/output_checks.py benchmarks/output-review "$work/review.html" --verify "$work/links"
for model in claude qwen andy; do python3 benchmarks/output_review.py "$model" "$work/links" "$work/run"; done
cp benchmarks/output-review/evidence.json "$work/run/"
python3 benchmarks/output_checks.py "$work/run" "$work/fresh.html" --verify "$work/links"
```
