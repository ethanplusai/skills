"""Matched before and after AI visibility run with the same decision harness."""
import argparse
from pathlib import Path

from bench import HEAD, HERE, cases, run

REVISION = "ad37794948d350ac630e0af301a2b1f11744a603"
FOLDER = HERE / "visibility"


def visibility_cases():
    original = [c for c in cases(HERE / "cases.txt") if c["topic"] == "ai-visibility"]
    fresh = list(cases(FOLDER / "fresh.txt"))
    for index, case in enumerate(fresh, 1):
        case["id"] = f"visibility-{index:02}"
    return original + fresh


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(visibility_cases(), args.output, REVISION, None, 3, baseline=HEAD)
