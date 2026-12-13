---
name: cross-model-testing
description: Benchmark a prompt, agent skill, tool workflow or model change across multiple models or providers. Use for controlled comparisons, blind evaluations, regression checks, model selection and reproducible evidence about whether a skill helps. For a second opinion on one proposal without a test set, use an independent review instead.
---

# Cross-model testing

Start with the decision the result will change. State the task, primary outcome, acceptable failure rate, serious errors that block release, and cost or latency limits when relevant. A good score alone cannot establish that instructions helped.

## Freeze the comparison

- Choose cases that resemble the user's work. Include a routine success, a case where no action is needed, ambiguous evidence, and failures that would hurt a user. Use unique IDs. Keep keys and rubrics outside participant workspaces.
- Freeze the cases, scoring rules, model IDs, versions, conditions, repeats, budget and stopping rule before testing. Separate development cases from fresh cases. If the key is wrong, version it and rescore every condition. If you tune on misses, reserve new cases to measure generalization.
- For each model run a baseline without the intervention and a candidate with it. Change one thing. For added review compare equivalent work with and without review. Keep task inputs, retrieval, tools, output format and limits matched. Two clients serving one model measure client configuration. If settings cannot match, explain the confound and compare within each model.
- Use approved models and budgets. Verify actual model identities. Keep credentials out of prompts and artifacts. Prefer synthetic or redacted data. Confirm permission before sending sensitive material to a new provider. Leave account settings unchanged.

## Run and score

Use a fresh context per trial or declare a fixed batch design. Counterbalance order when practical. Record the exact input, provider, resolved model, settings, latency, cost when available, and raw output or failure. Keep timeouts, invalid outputs and retries visible. Score against all planned attempts. Report completion separately. Repetitions do not create new scenarios.

Prefer executable checks against final artifacts, source data and constraints. For judgment calls, blind reviewers to the model and condition. Ask for supporting evidence, preserve dissent and resolve disagreements against the original requirements. A majority vote cannot overrule verifiable evidence. Keep review separate from generation unless review is the intervention being tested.

Use the [offline scorer](scripts/score.py) with the [input contract and example](references/scoring.md) for paired pass/fail results. The scorer takes already graded outcomes. Validate grades against raw evidence. Never let an answer grade itself.

## Report what changed

Show per-model baseline and candidate counts, paired gains and regressions, missing trials and failure types. Report severity, false alarms and missed positives where meaningful. For tasks with business totals, verify each segment independently. Compare latency and cost alongside correctness. Identify what failed, which findings survive independent checks and what remains unknown.

Recommend adoption only when the improvement matters for the intended task. Distinguish a decision quiz from a working tool, a working tool from a completed user task, and a small pilot from reliable production evidence. Preserve a replay command and sanitized evidence. If a provider is unavailable, name the gap and report the completed subset.
