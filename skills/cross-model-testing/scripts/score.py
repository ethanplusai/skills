"""Score paired binary outcomes without model calls or third-party packages."""
import argparse
from collections import Counter
import json
from pathlib import Path

ARMS = ("baseline", "candidate")
STATUSES = ("pass", "fail", "invalid", "timeout", "error")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def labels(xs):
    if (not isinstance(xs, list) or not xs or
            any(not isinstance(x, str) or not x.strip() or x != x.strip() for x in xs)
            or len(set(xs)) != len(xs)):
        raise ValueError("expected distinct nonempty labels")
    return xs


def score(plan, rows, *, details=False):
    if not isinstance(plan, dict) or set(plan) != {"models", "cases", "repeats"}:
        raise ValueError("expected models, cases and repeats")
    models, cases = labels(plan["models"]), labels(plan["cases"])
    n = plan["repeats"]
    if type(n) is not int or n < 1:
        raise ValueError("repeats must be a positive integer")
    records = {}
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != {"model", "case", "repeat", "arm", "status"}:
            raise ValueError(f"row {i}: wrong fields")
        model, case, rep, arm, status = (row[k] for k in ("model", "case", "repeat", "arm", "status"))
        if (model not in models or case not in cases or type(rep) is not int or not 1 <= rep <= n
                or arm not in ARMS or status not in STATUSES):
            raise ValueError(f"row {i}: outside plan or unknown status")
        key = model, case, rep, arm
        if key in records:
            raise ValueError(f"row {i}: duplicate trial")
        records[key] = status
    result = {}
    for model in models:
        counts = {arm: Counter() for arm in ARMS}
        changes = {"gains": [], "regressions": [], "unpaired": []}
        if details:
            changes["review"] = []
        for case in cases:
            for rep in range(1, n+1):
                a, b = [records.get((model, case, rep, arm), "missing") for arm in ARMS]
                for arm, value in zip(ARMS, (a, b)):
                    counts[arm][value] += 1
                if details and (a, b) != ("pass", "pass"):
                    changes["review"].append(dict(case=case, repeat=rep, baseline=a, candidate=b))
                if "missing" in (a, b):
                    changes["unpaired"].append([case, rep])
                elif (a == "pass") != (b == "pass"):
                    changes["gains" if b == "pass" else "regressions"].append([case, rep])
        total = len(cases)*n
        result[model] = {"planned_per_arm": total, **changes}
        for arm, counter in counts.items():
            result[model][arm] = dict(counts=dict(counter), pass_rate=counter["pass"]/total,
                                      completion=(counter["pass"]+counter["fail"])/total)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("trials", type=Path)
    parser.add_argument("--details", action="store_true",
                        help="include both statuses for every pair with at least one non-pass")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique)
        with args.trials.open(encoding="utf-8") as f:
            result = score(plan, (json.loads(line, object_pairs_hook=unique) for line in f if line.strip()),
                           details=args.details)
        print(json.dumps(result, indent=2))
        if any(row["unpaired"] for row in result.values()):
            parser.exit(1, "Incomplete comparison: missing planned trials\n")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
