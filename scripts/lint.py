#!/usr/bin/env python3
"""Structural lint for the wiki: offline, deterministic. Exit 1 only on errors."""
import re
import sys
from pathlib import Path

WIKI = Path(__file__).resolve().parent.parent / "wiki"
REQUIRED = ["title", "description", "type", "team", "verifiedOn", "updatedOn", "tags"]
TYPES = {"concept", "mechanism", "insight", "reference", "question", "hub"}
RETIRED_TAGS = {"quirks", "glossary", "notes", "raw"}
LONG_OK_TYPES = {"hub", "reference", "question"}
MAX_LINES = 200
LINK_RE = re.compile(r"\]\((\./[^)#\s]+)(?:#[^)]*)?\)")
BAD_LINK_RE = re.compile(r"\]\((\.\./[^)]*)\)|\[\[[^\]]+\]\]")


def frontmatter(text):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z]+):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip()
    return fm


def main():
    notes = {p.name: p.read_text() for p in sorted(WIKI.glob("*.md"))}
    errors, warnings, blank_regions = [], [], []
    inbound = {name: set() for name in notes}

    for name, text in notes.items():
        for target in LINK_RE.findall(text):
            target = target[2:]
            if target in notes:
                if target != name:
                    inbound[target].add(name)
            else:
                blank_regions.append(f"{name} -> {target}")
        for m in BAD_LINK_RE.finditer(text):
            errors.append(f"{name}: non-relative link {m.group(0)} (use ./slug.md)")

    for name, text in notes.items():
        meta_file = name.startswith("_")
        fm = frontmatter(text)
        if fm is None:
            errors.append(f"{name}: missing frontmatter")
            continue
        for key in REQUIRED:
            if not fm.get(key):
                errors.append(f"{name}: missing or empty `{key}`")
        if "sourceCommit" in fm and not fm["sourceCommit"]:
            errors.append(f"{name}: empty `sourceCommit` (delete the line if there are no bare refs)")
        ntype = fm.get("type", "")
        if ntype and ntype not in TYPES:
            errors.append(f"{name}: unknown type `{ntype}`")
        tags = {t.strip() for t in fm.get("tags", "").strip("[]").split(",")}
        for tag in sorted(tags & RETIRED_TAGS):
            errors.append(f"{name}: retired tag `{tag}`")

        headings = re.findall(r"^## (.+)$", text, re.M)
        if not meta_file and (not headings or headings[-1].strip() != "Related"):
            errors.append(f"{name}: `## Related` must be the last section")
        if ntype == "question" and "Work log" not in [h.strip() for h in headings]:
            errors.append(f"{name}: question note needs a `## Work log` section")

        lines = text.count("\n")
        if lines > MAX_LINES and ntype not in LONG_OK_TYPES:
            warnings.append(f"{name}: {lines} lines — check whether it holds two ideas")

        if not meta_file:
            n = len(inbound[name])
            if n == 0:
                errors.append(f"{name}: orphan (no inbound links)")
            elif n == 1:
                warnings.append(f"{name}: only 1 inbound link ({next(iter(inbound[name]))})")

    for label, items in (("ERROR", errors), ("WARN", warnings), ("BLANK REGION", blank_regions)):
        for item in items:
            print(f"{label}: {item}")
    print(f"\n{len(notes)} notes — {len(errors)} errors, {len(warnings)} warnings, "
          f"{len(blank_regions)} blank regions (wanted notes; not an error)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
