# How we test skills

[Seven standalone SEO tools](seo-family/README.md) have separate installation tests and a small paired model trial. Earlier scorecards keep their original populations. The local Andy model is a Minecraft assistant. Its historical results should be treated as out-of-domain behavior.

[Latest AI visibility comparison](visibility-evidence/README.md) shows where three models credited the wrong brand across 24 synthetic answers. [Ledgerleaf redesign](ledgerleaf-design-taste/README.md) tests the DesignTaste workflow and actual CSV downloads.

For replays that use historical commits, fetch the PR histories after cloning. Squash merges keep the final files but omit intermediate revisions.

```sh
git fetch origin refs/pull/2/head refs/pull/3/head refs/pull/4/head
```

[Ledgerleaf product test](ledgerleaf/README.md) exercises actual copy, invoice preview, CSV download, evidence reconciliation and launch reporting.

[What works across the 13 skills](acceptance/README.md) lists executable checks, observed outputs and remaining gaps.

[Judge full outputs](output-review/README.md) side by side across 13 skills. Vote before seeing which draft used the guide.

[Three-model advice comparison](visibility-models/README.md) reports 288 decisions across Claude, Qwen and Andy. It includes no-guide controls for the advice step, brand rate errors and an exploratory review queue.

[Transcript scoring](visibility-workflow/README.md) compares the two original workflows. [Target-specific follow-up](visibility-workflow/focused.md) reports 80% on 20 fresh decisions with three repetitions.

[Unseen AI visibility questions](visibility-v3/README.md) compares two pinned guides and a no-guide control on 20 new questions. Both guides scored 42/60, below the 54/60 target. Attribution and panel math accounted for 14 of 18 revised misses. Access fell from 15 to 13 correct. Generate the dashboard with `python3 benchmarks/dashboard.py benchmarks/visibility-v3 /tmp/visibility-v3.html --visibility`. The [calculator regressions](https://github.com/ethanplusai/skills/blob/117cc6c/tests/seo/test_package.py) exercise the installed script separately on reviewed JSONL records. Run `npm run test:skills` at that revision to check them.

[AI visibility target and transfer results](visibility-v2/README.md) shows 95% on the development set and 71.7% on questions held back during tuning. On held-back questions, the revised guide trailed the no-guide comparison by one answer. The interval for improvement over the previous guide includes zero. Seven of the 17 misses involve denominators or missing data (01, 02, 04). The next test should run the panel calculator on raw answer records and verify the decision against its output. Build the interactive report with `python3 benchmarks/dashboard.py benchmarks/visibility-v2 /tmp/visibility-v2.html --visibility`.

[AI visibility follow-up](visibility/README.md) compares the revised guide with the previous PR snapshot on 20 questions. Generate its interactive report with `python3 benchmarks/dashboard.py benchmarks/visibility /tmp/visibility.html --visibility`.

[Read the scorecard](results/README.md) · [Inspect the cases](cases.txt) · [Check the raw tool evidence](results/tools.json) · [Plan a field study](field-study.md)

The first public run asks whether one local model chooses a better next step when given a skill. It also tests whether the description fits the request and whether the shipped search tools produce the right outputs. These are three different questions, so there is no blended score.

## What to improve next

In the December 13, 2026 run, the candidate got 350 of 405 choices right, four more than the published snapshot. The paired interval for that change includes zero. Treat the overall lift over published as inconclusive. Most of the gap appears when comparing either guide to no guide.

| Priority | What failed | Next independent check |
| --- | --- | --- |
| AI visibility | Candidate answered 5 of 12 attempts correctly. It missed the JavaScript pricing and www scenario on all three attempts. | Give the agent fresh raw and rendered HTML plus per-host responses. Require it to identify the first access barrier, separate provider roles and avoid claiming citation coverage. |
| SEO evidence | The noindex and unapproved endorsement cases each fell from three correct to one. | Review the two missed answers against the actual instructions. Test an unseen private catalog page and a different testimonial with a known permission trail. |
| Traffic diagnosis | The model missed the share of gross losses on all three attempts, even though the comparator can compute it. | Require an actual CSV run and score loss attribution separately from the proposed intervention. |
| Launch measurement | The candidate missed the export selection question three times. | Supply a mix of Pages, Queries and analytics exports. Verify the chosen files and denominator before judging the explanation. |

The model consumed about 2,516 input tokens per candidate choice versus 92 without a guide. The next efficiency test should compare narrower reference selection at the same quality threshold. Do not infer a cost saving from locally cached response times.

## Reproduce the published run

Use Python 3.10+, Git and Node 20+. For inference, use a running local Ollama with the exact weights and version in [run.json](results/run.json). The runner never installs a model, starts a server, changes the user's agent settings or calls a paid provider. Run from the repo root. Keep results outside the checkout until reviewed.

```sh
# Check evidence and regenerate scores offline. No model or network required.
python3 -m unittest discover -s tests/benchmarks
python3 benchmarks/score.py benchmarks/results --check

# Fetch the pinned PR history if the candidate commit is absent locally.
git fetch origin refs/pull/2/head
work=$(mktemp -d)
python3 benchmarks/linked.py "$work/links"
python3 benchmarks/score.py benchmarks/results --check --links "$work/links"
python3 benchmarks/tools.py > "$work/tools.json"
diff -u benchmarks/results/tools.json "$work/tools.json"

# Collect a fresh local run. Rerunning resumes missing trials.
python3 benchmarks/bench.py "$work/new" --links "$work/links"
python3 benchmarks/route.py "$work/new" --links "$work/links"
python3 benchmarks/score.py "$work/new" --links "$work/links"
```

The first score command checks case identities, expected choices, matrix completeness, vanilla prompt hashes and scorecard drift. The second reconstructs every prompt from Git and hash-checked linked files. A hash checks reproducibility of the inputs. It cannot authenticate a model response. Review the raw rows and rerun independently.

For a smaller run, use `python3 benchmarks/bench.py "$work/seo" --skill seobird-seo` followed by `python3 benchmarks/score.py "$work/seo"`. To test a later candidate, commit it and pass its full SHA to both collection commands with `--candidate`. Use a new directory. The tool comparison intentionally executes only the two original pinned revisions. Review both before changing those pins.

## What enters the prompt

- Vanilla receives the question and four possible actions. Published adds the skill at [8ffb50d](https://github.com/ethanplusai/skills/tree/8ffb50d). Candidate uses [a8498a0](https://github.com/ethanplusai/skills/tree/a8498a0). Labels describe the snapshots when the run was designed.
- Links are resolved separately. Both conditions use DesignTaste [4c5c664](https://github.com/ethanplusai/designtaste/tree/4c5c664). Anywhere uses [f31c9ef](https://github.com/ethanplusai/anywhere/tree/f31c9ef) and [fc893a9](https://github.com/ethanplusai/anywhere/tree/fc893a9). Some skills have no change, which provides a repeatability check.
- Each section of cases.txt identifies the skill, topic and optional reference by basename. We supply the complete entry point and the preselected guide, if any. The new first-traffic reference exists only on the candidate. This isolates use of documentation once available. It bypasses autonomous reference discovery.
- Each line is question, keyed answer and three distractors separated by vertical bars. A deterministic shuffle based on case ID and repeat gives all three conditions identical choices in identical order for each pair. Only the rendered prompt is sent. Neither the key, condition label nor prior turns are supplied.
- The model produces a single constrained letter, with reasoning mode off and no tools. Trial order rotates by group to reuse the local prompt cache. Three seeds test sensitivity to presentation. A valid wrong answer always counts. Invalid generation or suspected truncation halts the run so a partial matrix cannot become a published result.
- The separate [routing probe](routing.txt) presents only the frontmatter with one in-scope and one out-of-scope request. The model chooses use or skip, with labels reversed on the second trial. This is a proxy for discovery. Actual host routing and multi-skill competition need their own tests.

## How to read a difference

Accuracy is the fraction of correct trials. Subtract the two scores on the same cases, in percentage points. The report also isolates prompts that actually changed. The overall average weights each case equally, so SEO has more influence than smaller skills.

For the 95% intervals, resample case IDs with replacement 2,000 times with seed 412, preserving each case's three attempts and paired conditions. Tiny groups have little resolution. A zero-width interval on unchanged examples says nothing about untested examples. The scenarios were curated by the implementer, informed by the guides and public launch playbooks. They are not a representative sample of production tasks. The answer key has not had independent human adjudication.

An early pilot exposed a length cue. We revised distractors, discarded the pilot and reran every case. The scorecard includes an answer-length baseline. Results still depend on wording, model and reference choice. Do not use them to compare unrelated models or promise search outcomes.

## What the tools actually did

The [tool harness](tools.py) extracts fixed Git archives into temporary directories. It uses synthetic CSVs, a clean home and no live search credentials. Three checks pass on both snapshots. The earlier comparator emitted an invalid numeric position for NaN. The candidate handles it as unknown. Four additional tasks require commands missing from the earlier snapshot. They are labeled unavailable, separate from wrong results. The candidate passes all eight.

For broader checks run `npm test`, `npm run test:skills` and `uvx --with "pillow<13" pytest tests/generate-image`. Passing unit tests is distinct from agent success. See the [evaluation protocol](review.md) for the next round.

## Improve without teaching the test

1. Freeze a baseline, rubric and candidate SHA. Inspect failures by skill, including the chosen distractors. Check ambiguous grading before changing instructions.
2. Repair the process, missing evidence or tool in the owning repo. Avoid inserting a benchmark answer into the guide.
3. Rerun the public bank and a separately authored private suite with the same settings. Use `--suite /path/to/private.txt` for both bench.py and score.py. Keep private inputs and logs outside this repository. No private holdout is included in the published numbers.
4. Investigate regressions before promoting a change. Record the numerator, denominator, paired uncertainty, time and cost. Publish failed trials too. Keep previous snapshots available through Git history.

## Explore offline

Run `python3 benchmarks/dashboard.py benchmarks/results "$work/skills.html"` to build a standalone interactive report. Filter by skill, search example wording, inspect regressions and expand a question to compare the model's choices against its key. No server or third-party assets are required.
