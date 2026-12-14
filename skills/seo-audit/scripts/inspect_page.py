"""Inspect saved source HTML without fetching anything or executing scripts."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit


class Signals(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = []
        self.robots = {}
        self.title = []
        self.h1 = []
        self.active = None
        self.base = None
        self.inert = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("template", "noscript"):
            self.inert += 1
        if self.inert:
            return
        a = {k: (v or "").strip() for k, v in attrs}
        if tag == "base" and self.base is None and "href" in a:
            self.base = a["href"]
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical.append(a.get("href", ""))
        if tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            bot = a["name"].lower()
            self.robots.setdefault(bot, []).append(a.get("content", "").lower())
        if tag in ("title", "h1"):
            self.active = tag
            getattr(self, tag).append("")

    def handle_data(self, text):
        if self.active and not self.inert:
            getattr(self, self.active)[-1] += text

    def handle_endtag(self, tag):
        if tag in ("template", "noscript"):
            self.inert = max(0, self.inert-1)
        if tag == self.active:
            self.active = None


def inspect(source, url):
    page = Signals()
    page.feed(source)
    page.close()
    base = urljoin(url, page.base or "")
    targets = [urljoin(base, x) if x else None for x in page.canonical]
    checks = []
    for bot, rules in page.robots.items():
        if any(re.search(r"(?:^|[,\s])(noindex|none)(?:$|[,\s])", rule) for rule in rules):
            checks.append(f"{bot} excludes indexing")
    if not targets:
        checks.append("No HTML canonical found")
    elif len(targets) > 1:
        checks.append("Multiple canonical declarations")
    elif targets[0] != url:
        checks.append("Check canonical destination")
    if len(page.title) != 1 or not page.title[0].strip():
        checks.append("Check title")
    return dict(url=url, titles=page.title, headings=page.h1, canonicals=targets,
                directives=page.robots, review=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("url", help="Final absolute URL for the captured page")
    args = parser.parse_args()
    try:
        parts = urlsplit(args.url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise ValueError("Expected an absolute HTTP(S) URL")
        print(json.dumps(inspect(args.html.read_text(encoding="utf-8-sig"), args.url), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
