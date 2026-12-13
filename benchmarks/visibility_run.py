"""Matched before and after AI visibility run with the same decision harness."""
import argparse
from pathlib import Path

from bench import HEAD, HERE, cases, run

REVISION = "ad37794948d350ac630e0af301a2b1f11744a603"
FOLDER = HERE / "visibility"
FOLLOWUP = HERE / "visibility-v2"
LATEST = "bcb45040f836881a9e86ff538816e17e61b05d32"


def visibility_cases():
    original = [c for c in cases(HERE / "cases.txt") if c["topic"] == "ai-visibility"]
    fresh = list(cases(FOLDER / "fresh.txt"))
    for index, case in enumerate(fresh, 1):
        case["id"] = f"visibility-{index:02}"
    return original + fresh


def transfer_cases():
    bank = list(cases(FOLLOWUP / "transfer.txt"))
    for index, case in enumerate(bank, 1):
        case["id"] = f"transfer-{index:02}"
    return bank


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--transfer", action="store_true", help="Compare the previous guide with its successor")
    args = parser.parse_args()
    if args.transfer:
        run(visibility_cases() + transfer_cases(), args.output, LATEST, None, 3, baseline=REVISION)
    else:
        run(visibility_cases(), args.output, REVISION, None, 3, baseline=HEAD)
