#!/usr/bin/env python3
"""Structural lint for the fieldnotes wiki: offline, deterministic. Exit 1 only on errors.

Checks what a machine can check: frontmatter completeness, folder/type agreement, the controlled
tag vocabulary, provenance resolution, link hygiene, and staleness budgets. It does not read for
meaning — contradictions and stale claims are /audit's job.
"""
import difflib
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "agent-wiki"

FOLDER_TYPES = {
    "sources": {"source"},
    "components": {"component"},
    "notes": {"concept", "mechanism", "insight", "procedure", "reference", "question"},
    "hubs": {"hub"},
}
TYPES = {t for ts in FOLDER_TYPES.values() for t in ts}
# Types carrying a claim that can perish, and so needing volatility/verifiedOn.
CLAIM_BEARING = {"concept", "mechanism", "insight", "procedure", "reference", "component"}
# Folders whose pages must resolve to a source, another note, or a repo.
NEEDS_PROVENANCE = {"notes", "components"}

BASE_KEYS = ["title", "description", "type", "tags", "updatedOn"]
SOURCE_KEYS = ["origin", "fetchedOn", "via", "outcome"]
OUTCOMES = {"filed", "nothing-new", "superseded"}
VOLATILITY_BUDGET = {"timeless": None, "slow": 365, "fast": 90}
# No local copy of a document exists, so what ages is when it was last read.
FETCHED_BUDGET = 180
PROCEDURE_BUDGET = 90
MAX_LINES = 200
MAX_INDEX_LINES = 300
BARE_REF_RE = re.compile(r"(?<![\w/.-])[\w-]+(?:/[\w.-]+)*\.[a-z]{1,5}:\d+")

FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+?)(?:#[^)]*)?\)")
WIKILINK_RE = re.compile(r"\[\[[^\]]+\]\]")
HEADING_RE = re.compile(r"^## (.+)$", re.M)
TAG_ENTRY_RE = re.compile(r"^- ([a-z0-9][a-z0-9-]*)")
TODAY = date.today()


def strip_fences(text):
    return FENCE_RE.sub("", text)


def frontmatter(text):
    """Parse the leading --- block. Inline lists only; folded scalars keep their marker."""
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


def as_list(value):
    return [v.strip().strip("'\"") for v in (value or "").strip("[]").split(",") if v.strip()]


def parse_date(value):
    try:
        return datetime.strptime((value or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def rel_to_wiki(base, target):
    """Resolve a relative link against base's directory; None if it escapes agent-wiki/."""
    resolved = (base.parent / target).resolve()
    try:
        return resolved.relative_to(WIKI).as_posix()
    except ValueError:
        return None


def load_tag_registry():
    """Return (all_tags, domain_tags). Domain tags are the subject vocabulary, not types or meta."""
    path = WIKI / "_tags.md"
    if not path.exists():
        return None, set()
    all_tags, domains, section = set(), set(), None
    for line in strip_fences(path.read_text()).splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
        m = TAG_ENTRY_RE.match(line)
        if m:
            all_tags.add(m.group(1))
            if section == "domains":
                domains.add(m.group(1))
    return all_tags, domains


def main():
    errors, warnings, info = [], [], []
    registry, domain_tags = load_tag_registry()
    if registry is None:
        print("ERROR: agent-wiki/_tags.md is missing — the tag registry is required")
        return 1

    pages = {}
    for path in sorted(WIKI.rglob("*.md")):
        text = path.read_text()
        rel = path.relative_to(WIKI).as_posix()
        folder = path.parent.relative_to(WIKI).as_posix()
        folder = "" if folder == "." else folder
        pages[rel] = {
            "path": path, "text": text, "fm": frontmatter(text), "folder": folder,
            "meta": path.name.startswith("_") and not folder,
        }

    inbound = {rel: set() for rel in pages}
    wanted = []

    # ── links ────────────────────────────────────────────────────────────────
    for rel, page in pages.items():
        body = strip_fences(page["text"])
        for m in WIKILINK_RE.finditer(body):
            errors.append(f"{rel}: [[wikilink]] syntax {m.group(0)} — use [text](../folder/slug.md)")
        for target in LINK_RE.findall(body):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            t_rel = rel_to_wiki(page["path"], target)
            if t_rel is None:
                where = ("user-docs/ — derived and never cited (invariant 8)"
                         if "user-docs" in target else "outside agent-wiki/")
                errors.append(f"{rel}: link to {target} points {where}")
            elif t_rel in pages:
                if t_rel != rel:
                    inbound[t_rel].add(rel)
            else:
                wanted.append(f"{rel} -> {t_rel}")

    # provenance counts as inbound: source pages are reached that way, not by body links
    for rel, page in pages.items():
        if not page["fm"]:
            continue
        for ref in as_list(page["fm"].get("sources")) + as_list(page["fm"].get("derivedFrom")):
            t_rel = rel_to_wiki(page["path"], ref)
            if t_rel in inbound and t_rel != rel:
                inbound[t_rel].add(rel)

    # ── per page ─────────────────────────────────────────────────────────────
    for rel, page in pages.items():
        path, text, fm, folder, is_meta = (
            page["path"], page["text"], page["fm"], page["folder"], page["meta"])
        if fm is None:
            errors.append(f"{rel}: missing or malformed frontmatter")
            continue

        ntype = fm.get("type", "")
        claim_bearing = ntype in CLAIM_BEARING and not is_meta

        required = list(BASE_KEYS)
        if ntype == "source":
            required += SOURCE_KEYS
        if claim_bearing:
            required.append("volatility")
        for key in required:
            if not fm.get(key):
                errors.append(f"{rel}: missing or empty `{key}`")

        if ntype and ntype not in TYPES:
            errors.append(f"{rel}: unknown type `{ntype}`")
        elif folder and ntype not in FOLDER_TYPES.get(folder, set()):
            allowed = ", ".join(sorted(FOLDER_TYPES.get(folder, {"—"})))
            errors.append(f"{rel}: type `{ntype}` doesn't belong in {folder}/ (allowed: {allowed})")

        tags = as_list(fm.get("tags"))
        for tag in tags:
            if tag not in registry:
                hint = difflib.get_close_matches(tag, sorted(registry), n=1)
                suffix = f" — did you mean `{hint[0]}`?" if hint else ""
                errors.append(f"{rel}: tag `{tag}` is not registered in _tags.md{suffix}")

        headings = [h.strip() for h in HEADING_RE.findall(strip_fences(text))]
        if not is_meta:
            if not headings or headings[-1] != "Related":
                errors.append(f"{rel}: `## Related` must be the last section")
            if ntype == "question" and "Work log" not in headings:
                errors.append(f"{rel}: question note needs a `## Work log` section")

        if folder in NEEDS_PROVENANCE:
            refs = as_list(fm.get("sources")) + as_list(fm.get("derivedFrom"))
            if not refs and not fm.get("repo"):
                errors.append(f"{rel}: no provenance — needs `sources`, `derivedFrom`, or `repo`")
            for ref in refs:
                if not (path.parent / ref).resolve().exists():
                    errors.append(f"{rel}: provenance `{ref}` does not exist")
        if fm.get("sourceCommit") and not fm.get("repo"):
            errors.append(f"{rel}: `sourceCommit` without `repo`")

        # bare file:line only resolves against a pinned commit
        if BARE_REF_RE.search(strip_fences(text)) and not fm.get("sourceCommit"):
            errors.append(f"{rel}: bare `file:line` reference but no `sourceCommit` to resolve it")

        if ntype == "source":
            outcome = fm.get("outcome", "")
            if outcome and outcome not in OUTCOMES:
                errors.append(f"{rel}: unknown outcome `{outcome}` ({' | '.join(sorted(OUTCOMES))})")
            body_headings = set(headings)
            # there is no local copy, so a summary can't be re-derived if the upstream changes
            if outcome == "filed" and "Excerpts" not in body_headings:
                errors.append(f"{rel}: `outcome: filed` needs an `## Excerpts` section — "
                              f"no local copy exists, so quotes are the only record")
            if outcome == "nothing-new" and not [
                    t for t in LINK_RE.findall(strip_fences(text))
                    if rel_to_wiki(path, t) in pages]:
                errors.append(f"{rel}: `outcome: nothing-new` must link the pages that cover it")
            fetched = parse_date(fm.get("fetchedOn"))
            if fetched and (TODAY - fetched).days > FETCHED_BUDGET:
                warnings.append(f"{rel}: source read {(TODAY - fetched).days}d ago — "
                                f"re-read before relying on it")
            if fm.get("origin"):
                twins = [r for r, pg in pages.items()
                         if r != rel and pg["fm"] and pg["fm"].get("origin") == fm["origin"]]
                if twins:
                    errors.append(f"{rel}: same `origin` as {twins[0]} — merge them, "
                                  f"keeping the later `fetchedOn`")

        # a procedure with no success criterion can't be verified by running it
        if ntype == "procedure" and "**Verify:**" not in text:
            errors.append(f"{rel}: procedure needs a `**Verify:**` line")

        volatility = fm.get("volatility")
        if claim_bearing and volatility:
            if volatility not in VOLATILITY_BUDGET:
                errors.append(f"{rel}: unknown volatility `{volatility}` (timeless | slow | fast)")
            elif volatility != "timeless":
                verified = parse_date(fm.get("verifiedOn"))
                budget = VOLATILITY_BUDGET[volatility]
                if not verified:
                    errors.append(f"{rel}: `verifiedOn` required when volatility is `{volatility}`")
                elif (TODAY - verified).days > budget:
                    age = (TODAY - verified).days
                    if ntype == "procedure" and age > PROCEDURE_BUDGET:
                        warnings.append(f"{rel}: last run {age}d ago — a procedure verified by "
                                        f"reading is unverified")
                    else:
                        warnings.append(f"{rel}: verified {age}d ago, past the "
                                        f"{budget}d budget for `{volatility}`")

        if fm.get("status") == "draft":
            info.append(f"{rel}: draft")

        if not is_meta and folder != "sources":
            n = len(inbound[rel])
            if n == 0:
                errors.append(f"{rel}: orphan — link it from a hub or a related page")
            elif n == 1:
                warnings.append(f"{rel}: only 1 inbound link ({next(iter(inbound[rel]))})")

        lines = text.count("\n")
        if lines > MAX_LINES and ntype not in {"hub", "reference", "question", "source"}:
            warnings.append(f"{rel}: {lines} lines — check whether it holds two ideas")

    # a documented component nothing references is either unused or unintegrated
    for rel, page in pages.items():
        if page["folder"] == "components":
            from_mech = [r for r in inbound[rel]
                         if pages[r]["fm"] and pages[r]["fm"].get("type") == "mechanism"]
            if not from_mech:
                warnings.append(f"{rel}: no mechanism page references this component")

    index = WIKI / "_index.md"
    if index.exists() and index.read_text().count("\n") > MAX_INDEX_LINES:
        warnings.append(f"_index.md: over {MAX_INDEX_LINES} lines — time to shard per folder")

    errors += check_readme_skills(ROOT)

    for label, items in (("ERROR", errors), ("WARN", warnings),
                         ("WANTED", wanted), ("INFO", info)):
        for item in items:
            print(f"{label}: {item}")

    print(f"\n{len(pages)} pages — {len(errors)} errors, "
          f"{len(warnings)} warnings, {len(wanted)} wanted notes (not an error)")
    return 1 if errors else 0


def check_readme_skills(root):
    """README's skill table must match `ls skills/`. That list has drifted repeatedly."""
    readme, skills = root / "README.md", root / "skills"
    if not readme.exists() or not skills.is_dir():
        return []
    on_disk = {p.parent.name for p in skills.rglob("SKILL.md")}
    listed = set(re.findall(r"^\| `/([a-z][a-z-]*)", readme.read_text(), re.M))
    if not listed:
        return []
    out = []
    for name in sorted(on_disk - listed):
        out.append(f"README.md: skill `/{name}` exists but is not in the table")
    for name in sorted(listed - on_disk):
        out.append(f"README.md: table lists `/{name}`, which has no skills/{name}/SKILL.md")
    return out


if __name__ == "__main__":
    sys.exit(main())
