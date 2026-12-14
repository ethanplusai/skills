"""Ship self-contained copies of the maintained SEO and launch tools. No network."""
import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SOURCE = SKILLS / "seobird-seo"


def resources():
    for skill, files in {
        "traffic-recovery": ["scripts/compare_pages.py", "references/traffic.md"],
        "ai-visibility": ["scripts/score_visibility.py", "references/ai-visibility.md",
                          "references/visibility-review.md", "references/panel-input.md"],
        "search-console": ["scripts/find_queries.py", "references/opportunities.md",
                           "references/measurement.md"],
        "programmatic-seo": ["references/programmatic.md"],
        "keyword-research": ["references/research.md"],
    }.items():
        for name in files:
            content = (SOURCE/name).read_text()
            if skill == "keyword-research":
                content = content.replace("skills/seobird-seo/", "skills/keyword-research/")
                content = content.replace(" as described in [Traffic diagnosis](traffic.md)", "")
            yield SKILLS/skill/name, content, False

    # Limit packaged files to tracked source, excluding local caches or provider data.
    paths = subprocess.check_output(["git", "ls-files", "skills/seobird-seo/scripts/research"],
                                    cwd=ROOT, text=True).splitlines()
    if not any(p.endswith("/seo") for p in paths):
        raise ValueError("Missing research CLI")
    for name in paths:
        source = ROOT/name
        yield SKILLS/"keyword-research"/source.relative_to(SOURCE), source.read_text(), source.name == "seo"

    dest = SKILLS/"first-traffic/scripts"
    csv = (SKILLS/"launch-audit/scripts/lib/csv.mjs").read_text()
    start = csv.index("export function parseCsv(")
    yield dest/"csv.mjs", csv[start:csv.index("\n}", start)+2]+"\n", False
    script = (SKILLS/"post-launch/scripts/first-traffic.mjs").read_text()
    yield dest/"first-traffic.mjs", script.replace("../../launch-audit/scripts/lib/csv.mjs", "./csv.mjs"), False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, text, executable in resources():
        if args.check:
            if not path.is_file() or path.read_text() != text or executable and not path.stat().st_mode & 0o111:
                raise SystemExit(f"Run python3 scripts/pack-seo.py to refresh {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            if executable:
                path.chmod(0o755)
