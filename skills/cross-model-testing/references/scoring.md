# Replay a paired comparison

Use Python 3.10 or newer. Keep the rubric, input hashes, run settings, raw responses and grading evidence alongside these two files. Keep all sensitive evidence local.

Save a plan as `plan.json`. Give each provider, model and configuration a distinct label. Record resolved IDs. Use the same cases and repeat count for both arms.

```json
{"models":["local/model-a","hosted/model-b"],"cases":["invoice"],"repeats":1}
```

Save one graded record per planned attempt in `trials.jsonl`.

```json
{"model":"local/model-a","case":"invoice","repeat":1,"arm":"baseline","status":"fail"}
{"model":"local/model-a","case":"invoice","repeat":1,"arm":"candidate","status":"pass"}
{"model":"hosted/model-b","case":"invoice","repeat":1,"arm":"baseline","status":"pass"}
{"model":"hosted/model-b","case":"invoice","repeat":1,"arm":"candidate","status":"timeout"}
```

```sh
python3 /path/to/cross-model-testing/scripts/score.py plan.json trials.jsonl
```

The example records a gain for model A and a regression for model B. Mark a valid but wrong answer `fail`, a malformed answer `invalid`, a service failure `error` and a deadline breach `timeout`. Only `pass` earns credit. Completion counts pass and fail. Rates are fractions of planned attempts. Any observed change into or out of pass is a gain or regression. Inspect the failure statuses before attributing changes to instructions.

Missing rows count against planned rates and appear as unpaired cases, excluded from gain and regression lists. Exit 1 means an incomplete run. Exit 2 means invalid data, including duplicates or unexpected cases. Never overwrite an initial failure with a retry. Keep retries in a separate run. The script never calls a provider.

For open-ended work, define observable requirements before testing. For example, give each participant identical exports and ask for a loss diagnosis. Independently compute the totals, check segment attribution, and reject unsupported causes. Track errors separately even if a single failed requirement blocks the overall pass.

Use `--details` for a review list. It shows both statuses whenever either arm missed, including cases where both failed and aggregate scores barely changed. Investigate shared misses and distinguish wrong answers from provider timeouts. A passing comparison run only means the data is complete. Inspect the outcomes before deciding to adopt a change.
