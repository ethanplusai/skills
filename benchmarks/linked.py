"""Fetch only pinned public SKILL.md files, never execute downloaded scripts."""
import argparse
import base64
import json
from pathlib import Path
import urllib.request

from bench import DESIGN, MEMORY, digest

HASHES = {
    "design-taste": ("908d09e264432503abb6fe6e488a46df8e951709b1fed5c8051da1d85a680a0e",) * 2,
    "anywhere": ("4fcd48e1b0084949c0fccec37bf44d174e2d88d5c67527a710133e723e23437d",
                 "a5f59104c4b5e2bcdc292769dd62df1a0c5e8b11c36f2f85b957782a9b2fb2c9"),
}


def linked_files(root, fetch=False):
    for n, arm in enumerate(("published", "candidate")):
        for name, repo, prefix, commit in [
            ("anywhere", "anywhere", "skill", MEMORY[n]),
            ("design-taste", "designtaste", "skills", DESIGN),
        ]:
            target = root / arm / name / "SKILL.md"
            if fetch and not target.exists():
                url = f"https://api.github.com/repos/ethanplusai/{repo}/contents/{prefix}/{name}/SKILL.md?ref={commit}"
                with urllib.request.urlopen(url, timeout=30) as response:
                    data = base64.b64decode(json.load(response)["content"]).decode()
                if digest(data) != HASHES[name][n]:
                    raise ValueError(f"Unexpected upstream content for {name}")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(data)
            if digest(target.read_text()) != HASHES[name][n]:
                raise ValueError(f"Wrong linked skill version at {target}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    linked_files(p.parse_args().root, fetch=True)
