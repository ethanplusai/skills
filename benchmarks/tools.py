"""Run pinned SEO and launch scripts on synthetic exports in a disposable directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from bench import BASE, HEAD, HERE

PAGES = "Top pages,Clicks,Impressions,Position\n"
QUERIES = "Top queries,Clicks,Impressions,Position\n"


def execute():
    results = {}
    for version, commit in [("published", BASE), ("candidate", HEAD)]:
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            # Only these two hard-coded Git snapshots execute, never a caller-supplied revision.
            archive = subprocess.check_output(["git", "-C", str(HERE.parent), "archive", commit,
                                               "skills/seobird-seo", "skills/post-launch", "skills/launch-audit"])
            subprocess.run(["tar", "-x", "-C", d], input=archive, check=True)
            seo = home / "skills/seobird-seo/scripts"
            compare = seo / "compare_pages.py"
            queries = seo / "find_queries.py"
            traffic = home / "skills/post-launch/scripts/first-traffic.mjs"
            env = {"HOME": d, "PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"}

            def probe(name, tool, files, expected, pick, args=(), exit_code=0):
                record = results.setdefault(name, {"expected": expected})
                if not tool.is_file():
                    record[version] = {"status": "unavailable"}
                    return
                paths = []
                for i, data in enumerate(files):
                    path = home / f"export-{i}.csv"
                    path.write_text(data, encoding="utf-8-sig")
                    paths.append(path)
                process = subprocess.run(["node" if tool.suffix == ".mjs" else sys.executable, tool, *paths, *args],
                                         cwd=d, env=env, capture_output=True, text=True, timeout=20)
                if process.returncode != exit_code:
                    record[version] = {"status": "error", "exit": process.returncode}
                    return
                try:
                    value = pick(json.loads(process.stdout) if process.stdout else process.stderr)
                    # Round trip tuples and reject NaN or Infinity in measured fields.
                    value = json.loads(json.dumps(value, allow_nan=False))
                    record[version] = {"status": "pass" if value == expected else "fail", "observed": value}
                except (ValueError, KeyError, TypeError, IndexError):
                    record[version] = {"status": "fail", "observed": "Invalid output"}

            probe("Exposure and response", compare,
                  [PAGES + "/guide,100,1000,9\n", PAGES + "/guide,60,800,8\n"],
                  [-40, -20, -20], lambda x: [x["matched_click_delta"], x["losses"][0]["exposure_term"],
                                            x["losses"][0]["response_term"]])
            probe("Missing rows stay unknown", compare,
                  [PAGES + "/a,10,90,3\n/b,7,20,9\n", PAGES + "/b,6,23,9\n"],
                  [-1, ["/a"]], lambda x: [x["matched_click_delta"], x["before_only_sample"]])
            probe("Non-finite position", compare, [PAGES + "/a,2,30,2\n", PAGES + "/a,1,20,NaN\n"],
                  None, lambda x: x["losses"][0]["position_after"])
            probe("Duplicate pages", compare, [PAGES + "/a,3,20,2\n"*2, PAGES],
                  True, lambda x: "duplicate" in x, exit_code=2)
            probe("Combined comparison and refresh", queries,
                  [QUERIES + "what can I use instead of this tool,2,800,9\n"],
                  [["long", "comparison", "refresh"], 0.0025], lambda x: [x["rows"][0]["tags"], x["rows"][0]["ctr"]])
            probe("Reject page totals as query evidence", queries, [PAGES + "/a,3,20,2\n"],
                  True, lambda x: "Queries export" in x, exit_code=2)
            probe("Early brand discovery", traffic, [QUERIES, QUERIES + "Art,2,40,4\ncart,5,400,12\n"],
                  [2, 5], lambda x: [x["visibleAfter"][k]["clicks"] for k in ("brand", "nonBrand")], ["Art"])
            probe("Matched movement into top ten", traffic,
                  [QUERIES + "a,2,30,11\nb,1,20,30\nc,1,12,14\n", QUERIES + "b,4,40,9\nc,2,11,17\nd,3,30,1\n"],
                  [3, 2, 1, 1], lambda x: [x["prior11to30"][k] for k in ("total", "matched", "missing", "movedToTop10")],
                  ["Art"])
    return results


if __name__ == "__main__":
    results = execute()
    print(json.dumps(results, indent=2, allow_nan=False))
    if any(r["candidate"]["status"] != "pass" for r in results.values()):
        sys.exit(1)
