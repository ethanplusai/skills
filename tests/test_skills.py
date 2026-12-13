"""Parse real YAML and resolve relative documentation links, including nested guides."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1] / "skills"


@pytest.mark.parametrize("skill", sorted(ROOT.glob("*/SKILL.md")), ids=lambda p: p.parent.name)
def test_skill(skill):
    _, front, body = skill.read_text().split("---\n", 2)
    meta = yaml.safe_load(front)
    assert meta["name"] == skill.parent.name and len(meta["name"]) <= 64
    description = meta["description"]
    assert isinstance(description, str) and 0 < len(description.strip()) <= 1024
    assert not re.search(r"[<>]", description)
    assert body.strip()
    for doc in skill.parent.rglob("*.md"):
        for link in re.findall(r"\]\(([^)\s]+)\)", doc.read_text()):
            url = urlsplit(link)
            if not url.scheme and url.path and not url.path.startswith("/"):
                assert (doc.parent / unquote(url.path)).exists(), (doc, link)


def test_brand_guide_covers_review_and_handoff():
    skill = ROOT / "on-brand"
    guide = (skill / "SKILL.md").read_text()
    template = (skill / "references/brand-md-template.md").read_text()
    for heading in ("Voice", "Colour", "Type", "Accessibility", "Checklist before you ship", "Where things live"):
        assert f"## {heading}\n" in template
    assert "references/brand-md-template.md" in guide
    assert "Never carry one brand" in guide
    assert "When a request conflicts with the guide, ask" in guide
