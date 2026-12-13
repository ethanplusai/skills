# Ledgerleaf product test

Open index.html with receipts.png alongside it. This offline prototype uses fictional invoices and has no account, payment or upload path. Exclude the repeat, export the two-row preview and restore both records. Expected totals are $1,200 and $720.

The page combines the existing brand tokens, hand-written copy and the [guided image brief](../output-review/claude.jsonl) from the image skill. OpenAI image generation produced the original receipt photograph directly. This tests the prompt and layout. It does not test the CLI provider adapter or demonstrate a creative advantage over a baseline.

## Verification

With [the implementation snapshot](https://github.com/ethanplusai/skills/tree/423dc10699e058fea4b156143595894890f62845) in local Git history, run the first command to build a single file. The second uses a locally available Playwright package and Chrome. It checks horizontal overflow, image loading, preview totals, exact exported CSV bytes and undo at three widths, blocking network requests.

```sh
work=$(mktemp -d)
python3 benchmarks/ledgerleaf/verify.py --standalone "$work/ledgerleaf.html"
node benchmarks/ledgerleaf/test.cjs "$work/ledgerleaf.html" "$work"
```

The verifier exercises the pinned tools and checks three outcomes.

- Required wording passes on the hero. Changing $12/month to $120/month or adding an unapproved promise fails.
- Two sets of annotations each recommend the product once in two answers. The second credits the wrong answer. The comparison withholds the rate and reports both conflicting IDs. Agreement on the reviewed IDs releases the report. Two reviewers can still make the same mistake.
- In the synthetic launch export, branded clicks rose by 80. Non-brand visible clicks fell by 40, including a 30-click loss on matched queries. The overall gain of 40 hides that decline. These inputs demonstrate measurement only.
