# Attribution workflow protocol

Freeze 24 synthetic target decisions before implementation. Each target owns only its lowercase name followed by .example. The input is plain answer prose and resolved HTTP destinations. The last field is the grading key and never enters a prompt. Conditional advice counts, neutral descriptions and quoted third-party preferences do not.

Compare the previous guide and calculator with the revised workflow using local Qwen3 8B, temperature 0.2, three paired seeds per target, no retries or post-run tuning. Both arms receive the entry point, guide, target, prose and URLs. The prior model supplies named and recommended flags. The new model lists positively recommended brands. Both calculators determine link ownership and aggregate all 24 rows by target including one extra timeout per target. Add an all-error cohort to check null rates.

Primary target is at least 65/72 completely correct triples (90%). Report each flag and the exact panel summaries separately. Failures never earn decision points. This is a new assisted task, separate from multiple choice. Repeated prompts, shared answers and same-author cases limit generalization.

## Follow-up after opening the first results

Keep the first comparison intact. The exploratory follow-up uses a single boolean per target with the revised snapshot. Map true to a pick of that target, false to an empty list. Preserve invalid outputs as misses. Test that same method once on 20 fresh target decisions with three seeds and a 54/60 threshold. No head-to-head lift claim on the new set.
