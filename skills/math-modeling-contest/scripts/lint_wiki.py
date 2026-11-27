#!/usr/bin/env python3
"""Lint ~/software/math-modeling-wiki. Exit 1 on broken links / orphans / missing index."""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

WIKI = Path("/home/ubuntu/software/math-modeling-wiki")
PAGE_DIRS = ["concepts", "cases", "errors", "entities", "comparisons", "queries"]
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")


def main() -> int:
    pages: dict[str, Path] = {}
    for d in PAGE_DIRS:
        root = WIKI / d
        if root.exists():
            for f in root.rglob("*.md"):
                pages[f.stem] = f

    inbound: dict[str, set[str]] = defaultdict(set)
    broken: list[tuple[str, str]] = []
    low_out: list[tuple[str, int]] = []
    missing_fm: list[str] = []
    for slug, path in pages.items():
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            missing_fm.append(slug)
        links = [m.group(1).strip() for m in LINK_RE.finditer(text)]
        if len(links) < 2:
            low_out.append((slug, len(links)))
        for target in links:
            inbound[target].add(slug)
            if target not in pages:
                broken.append((slug, target))

    index = (WIKI / "index.md").read_text(encoding="utf-8")
    index_links = {m.group(1).strip() for m in LINK_RE.finditer(index)}
    missing_index = [s for s in pages if s not in index_links]
    orphans = [s for s in pages if not inbound[s]]

    print(f"pages={len(pages)}")
    print(f"broken={broken}")
    print(f"orphans={orphans}")
    print(f"low_outbound={low_out}")
    print(f"missing_index={missing_index}")
    print(f"missing_frontmatter={missing_fm}")

    bad = broken or orphans or missing_index or missing_fm
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
