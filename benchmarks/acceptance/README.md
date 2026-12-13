# What works across the 13 skills

These are task checks. A passing fixture proves a specific behavior. A stronger claim requires repeated improvement against an unassisted baseline on fresh work. The earlier [draft comparison](../output-review/README.md) is retained separately.

## What you can inspect

| Skill | Observed result | Limit |
| --- | --- | --- |
| SEObird SEO | [Answer IDs and traffic breakdown](seo.json) agree with six manually reviewed answers and two page exports. The top loss remains 75% even with a one-row display limit. | Human recommendation labels, synthetic data. Wrong IDs at the right rate now fail the test. |
| Pre-launch | A fixture build passes and a failing fixture blocks release. | Production rollback access needs a person. |
| Launch audit | A checkout path that ends at a configured sandbox now blocks production. Previously it was just a redirect advisory. | Configure known sandbox hosts. This is a recorded crawl, no payment. |
| Post-launch | A query moving into the top ten is reported alongside coverage of the original cohort. No matched queries gives an unavailable rate. | No proof that a launch channel caused growth. |
| Conductor | Session listing and transcript tests use isolated homes with duplicate rollouts, live and stale entries. | No real messages sent. |
| Conductor digest | An unreadable transcript now appears in the Markdown warnings. The digest excludes itself. | A waiting guess is still a guess. |
| Conductor watch | Tests distinguish a user echo, a real assistant reply, timeout and ended sessions. | Timeouts cannot prove current status. |
| Conductor worktree | Now refuses a failed Git status check as well as a dirty repository. | Tested on temporary repositories and a failing Git stub. |
| Generate image | The actual output processor rotates a sideways input before fitting it. The test reopens the PNG and verifies pixel orientation and size. | Fixture pixels. Creative quality and live provider reliability are unproven. |
| Design Taste | [With guide](design-guided.txt) and [without](design-plain.txt) fit three Chrome widths. At 390px the guided trial button ends at 327px versus 593px. | [Layout](sizes.json) passed for both. No signup backend or conversion claim. |
| On-brand | [With guide](copy-guided.txt) and [without](copy-plain.txt) respect preview before confirmation and avoid invented savings. Only the baseline includes price. | One copy brief. No preference winner. |
| Anywhere | The [guided handoff](memory-guided.txt) and [fresh reader](resume-guided.txt) preserved a monthly decision, owner, deadline and open tax question. The [baseline](resume-plain.txt) did too. | Isolated text transfer. No live connector, writes or account-level memory tested. |
| Cross-model testing | The scorer exposes joint failures with --details, rejects duplicates and separates missing runs from regressions. | A complete run can still have poor results. |

## Reproduce the checks

The [implementation under test](https://github.com/ethanplusai/skills/tree/d5c50d07e6967a2d8db10a28fce596d6af7b1418) carries the Node, image and package tests. In that snapshot run `npm test`, `npm run test:skills` and `uvx --with "pillow<13" pytest tests/generate-image -q`. The merged tree should contain both these checks and the benchmark tests.

On the benchmark branch, fetch the implementation commit for calculator replay. For rendering use a local Playwright installation with Chrome available. The renderer disables page scripts and aborts requests. Use a temporary directory for optional screenshots. Browser font metrics can differ.

```sh
python3 -m unittest discover -s tests/benchmarks
python3 benchmarks/acceptance_check.py
node benchmarks/acceptance/render.cjs "$(mktemp -d)"
```

The [design and memory prompts](brief.json) and [copy prompt](copy-brief.txt) each ran once per arm in separate Claude Opus 5.5 sessions with tools disabled. Plain ran first. Guided used the pinned candidate text from [linked.py](../linked.py) or the on-brand skill at d5c50d0. A fresh reader received only the handoff and a request for offer, open question, owner, task and date. The resume validator checks key terms and excluded text. Read the files to verify the decision itself. The static responses are preserved with the Markdown fences returned by the model. These small diagnostics are subject to order and sampling effects.
