#!/usr/bin/env python3
"""Structural lint for the wiki: offline, deterministic. Exit 1 only on errors.

Checks what a machine can check: frontmatter completeness, folder/type agreement, the controlled
tag vocabulary, sources, link hygiene, and staleness budgets. It does not read for
meaning — contradictions and stale claims are /audit's job.
"""
import difflib
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
PLANS = ROOT / "plans"
PLAN_NAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[A-Za-z0-9][A-Za-z0-9-]*\.md$")
PLAN_STATUSES = {"open", "shipped", "abandoned"}

FOLDER_TYPES = {
    "systems": {"system"},
    "notes": {"note", "procedure"},
    "hubs": {"hub"},
}
TYPES = {t for ts in FOLDER_TYPES.values() for t in ts}
# Types carrying a claim that can perish, and so needing volatility/verifiedOn.
CLAIM_BEARING = {"note", "procedure", "system"}
# Folders whose pages must cite a document, the user, another note, or a repo.
NEEDS_PROVENANCE = {"notes", "systems"}

BASE_KEYS = ["title", "description", "type", "tags", "updatedOn"]
# Documents are cited by URL; the user's own decisions by date.
SOURCE_RE = re.compile(r"^(https?://\S+|user:\d{4}-\d{2}-\d{2})$")
VOLATILITY_BUDGET = {"timeless": None, "slow": 365, "fast": 90}
PROCEDURE_BUDGET = 90
MAX_LINES = 200
MAX_RULE_LINES = 50
MAX_INDEX_LINES = 300
BARE_REF_RE = re.compile(r"(?<![\w/.-])[\w-]+(?:/[\w.-]+)*\.[a-z]{1,5}:\d+")

FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+?)(?:#[^)]*)?\)")
WIKILINK_RE = re.compile(r"\[\[[^\]]+\]\]")
HEADING_RE = re.compile(r"^## (.+)$", re.M)
# Reference-style citations: `[n]` or `[text][label]` after a claim, `[label]: <url>` under ## Sources.
REF_DEF_RE = re.compile(r"^\[([^\]\s][^\]]*)\]:\s+(\S+)", re.M)
REF_USE_RE = re.compile(r"\]\[([^\]]+)\]|(?<![\]\w!])\[(\d+)\](?![(\[:])")
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")
CODE_URL_RE = re.compile(r"github\.com/[^/]+/[^/]+/(?:blob|tree)/")  # code, covered by drift, not `sources`
TAG_ENTRY_RE = re.compile(r"^- ([a-z0-9][a-z0-9-]*)")
TODAY = date.today()


def strip_fences(text):
    return FENCE_RE.sub("", text)


def frontmatter(text):
    """Parse the leading --- block. Inline lists only; folded scalars keep their marker; a ` # `
    comment after a value is dropped (a `#` with no space before it, as in a URL anchor, is kept)."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z]+):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = re.sub(r"\s+#.*$", "", m.group(2)).strip()
    return fm


def as_list(value):
    return [v.strip().strip("'\"") for v in (value or "").strip("[]").split(",") if v.strip()]


def parse_date(value):
    try:
        return datetime.strptime((value or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def rel_to_wiki(base, target):
    """Resolve a relative link against base's directory; None if it escapes wiki/."""
    resolved = (base.parent / target).resolve()
    try:
        return resolved.relative_to(WIKI).as_posix()
    except ValueError:
        return None


def load_tag_registry():
    """Return (all_tags, domain_tags, aliases). Domain tags are the subject vocabulary, not types or
    meta. aliases maps each rejected spelling (`- tag — not: a, b`) to its registered tag."""
    path = WIKI / "_tags.md"
    if not path.exists():
        return None, set(), {}
    all_tags, domains, aliases, section = set(), set(), {}, None
    for line in strip_fences(path.read_text()).splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
        m = TAG_ENTRY_RE.match(line)
        if m:
            all_tags.add(m.group(1))
            if section == "domains":
                domains.add(m.group(1))
            rejected = re.search(r"\bnot:\s*(.+)$", line)
            if rejected:
                for alias in re.split(r"[,\s]+", rejected.group(1).strip()):
                    if re.fullmatch(r"[a-z0-9][a-z0-9-]*", alias):
                        aliases[alias] = m.group(1)
    return all_tags, domains, aliases


def check_prefix(stem, domains, aliases):
    """A filename's subsystem prefix must be a registered domain tag, spelled exactly."""
    for alias in sorted(aliases, key=len, reverse=True):
        if stem == alias or stem.startswith(alias + "-"):
            fixed = aliases[alias] + stem[len(alias):]
            return "error", (f"filename starts with `{alias}`, a rejected spelling of `{aliases[alias]}` — "
                             f"rename to {fixed}.md")
    if any(stem == d or stem.startswith(d + "-") for d in domains):
        return None
    tokens = stem.split("-")
    for n in range(1, min(3, len(tokens)) + 1):
        prefix = "-".join(tokens[:n])
        for domain in domains:
            if prefix != domain and difflib.SequenceMatcher(None, prefix, domain).ratio() >= 0.85:
                return "warn", (f"filename starts with `{prefix}`, close to the domain tag `{domain}` — use "
                                f"`{domain}-` if the page is about that subsystem")
    return None


def main():
    errors, warnings, info = [], [], []
    registry, domain_tags, aliases = load_tag_registry()
    if registry is None:
        print("ERROR: wiki/_tags.md is missing — the tag registry is required")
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
    stubs = []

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
                if "user-docs" in target:
                    where = "into user-docs/ — saved explanations are derived, never cited"
                elif "plans/" in target:
                    where = "into plans/ — plans go stale; link from the plan instead"
                else:
                    where = "outside wiki/"
                errors.append(f"{rel}: link to {target} points {where}")
            elif t_rel in pages:
                if t_rel != rel:
                    inbound[t_rel].add(rel)
            else:
                errors.append(f"{rel}: link to missing page {t_rel} — create it as a stub")

    # derivedFrom counts as inbound: a page built on another is reached that way too
    for rel, page in pages.items():
        if not page["fm"]:
            continue
        for ref in as_list(page["fm"].get("derivedFrom")):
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
        is_stub = fm.get("status") == "stub"
        claim_bearing = ntype in CLAIM_BEARING and not is_meta and not is_stub

        required = list(BASE_KEYS)
        if claim_bearing:
            required.append("volatility")
        for key in required:
            if not fm.get(key):
                errors.append(f"{rel}: missing or empty `{key}`")

        if is_meta and ntype == "meta":
            pass
        elif ntype and ntype not in TYPES:
            errors.append(f"{rel}: unknown type `{ntype}`")
        elif folder and ntype not in FOLDER_TYPES.get(folder, set()):
            allowed = ", ".join(sorted(FOLDER_TYPES.get(folder, {"—"})))
            errors.append(f"{rel}: type `{ntype}` doesn't belong in {folder}/ (allowed: {allowed})")

        tags = as_list(fm.get("tags"))
        if not is_meta:
            found = check_prefix(path.stem, domain_tags, aliases)
            if found:
                (errors if found[0] == "error" else warnings).append(f"{rel}: {found[1]}")

        for tag in tags:
            if tag in aliases:
                errors.append(f"{rel}: tag `{tag}` is a rejected spelling — use `{aliases[tag]}`")
            elif tag not in registry:
                hint = difflib.get_close_matches(tag, sorted(registry), n=1)
                suffix = f" — did you mean `{hint[0]}`?" if hint else ""
                errors.append(f"{rel}: tag `{tag}` is not registered in _tags.md{suffix}")

        headings = [h.strip() for h in HEADING_RE.findall(strip_fences(text))]
        if not is_meta:
            if not headings or headings[-1] != "Related":
                errors.append(f"{rel}: `## Related` must be the last section")

        if folder in NEEDS_PROVENANCE and not is_stub:
            cited, derived = as_list(fm.get("sources")), as_list(fm.get("derivedFrom"))
            if not cited and not derived and not fm.get("repo"):
                errors.append(f"{rel}: no source — needs `sources`, `derivedFrom`, or `repo`")
            for ref in cited:
                if not SOURCE_RE.match(ref):
                    errors.append(f"{rel}: source `{ref}` must be a URL or `user:YYYY-MM-DD`")
            for ref in derived:
                if not (path.parent / ref).resolve().exists():
                    errors.append(f"{rel}: derivedFrom page `{ref}` does not exist")
        body = CODE_SPAN_RE.sub("", strip_fences(text[text.find("\n---", 4) + 4:]))
        defined = {label.lower(): url for label, url in REF_DEF_RE.findall(body)}
        used = {(a or b).lower() for a, b in REF_USE_RE.findall(REF_DEF_RE.sub("", body))}
        for label in sorted(used - defined.keys()):
            errors.append(f"{rel}: citation [{label}] has no `[{label}]: <url>` under ## Sources")
        for label in sorted(defined.keys() - used):
            warnings.append(f"{rel}: [{label}] is listed under ## Sources but no claim cites it")
        listed = set(as_list(fm.get("sources")))
        for label, url in sorted(defined.items()):
            if url.startswith(("http://", "https://")) and url not in listed \
                    and not CODE_URL_RE.search(url):
                errors.append(f"{rel}: source [{label}] {url} is missing from frontmatter `sources`")
        if fm.get("sourceCommit") and not fm.get("repo"):
            errors.append(f"{rel}: `sourceCommit` without `repo`")

        # bare file:line only resolves against a pinned commit
        if BARE_REF_RE.search(strip_fences(text)) and not fm.get("sourceCommit"):
            errors.append(f"{rel}: bare `file:line` reference but no `sourceCommit` to resolve it")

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

        status = fm.get("status")
        if status and status not in {"settled", "draft", "stub"}:
            errors.append(f"{rel}: unknown status `{status}` (settled | draft | stub)")
        if status == "draft":
            info.append(f"{rel}: draft")
        if is_stub:
            stubs.append(f"{rel}: {fm.get('title', '')}")

        if not is_meta:
            n = len(inbound[rel])
            if n == 0:
                errors.append(f"{rel}: orphan — link it from a hub or a related page")
            elif n == 1 and ntype != "hub" and "standards" not in tags:
                warnings.append(f"{rel}: only 1 inbound link ({next(iter(inbound[rel]))})")

        lines = text.count("\n")
        if "standards" in tags and ntype == "note" and lines > MAX_RULE_LINES:
            warnings.append(f"{rel}: rule is {lines} lines, over {MAX_RULE_LINES} — split it, or move the "
                            f"explanation to a note on its topic hub")
        elif lines > MAX_LINES and ntype != "hub" and "|" not in text:
            warnings.append(f"{rel}: {lines} lines — check whether it holds two ideas")

    # a documented system nothing references is either unused or unintegrated
    for rel, page in pages.items():
        if page["folder"] == "systems":
            from_notes = [r for r in inbound[rel] if pages[r]["folder"] == "notes"]
            if not from_notes:
                warnings.append(f"{rel}: no note references this system")

    index = WIKI / "_index.md"
    if index.exists() and index.read_text().count("\n") > MAX_INDEX_LINES:
        warnings.append(f"_index.md: over {MAX_INDEX_LINES} lines — time to shard per folder")

    errors += check_readme_skills(ROOT)
    errors += check_skill_frontmatter(ROOT)
    errors += check_plans()

    for label, items in (("ERROR", errors), ("WARN", warnings),
                         ("STUB", stubs), ("INFO", info)):
        for item in items:
            print(f"{label}: {item}")

    print(f"\n{len(pages)} pages — {len(errors)} errors, "
          f"{len(warnings)} warnings, {len(stubs)} stubs")
    return 1 if errors else 0


def check_plans():
    """plans/ files: dated filenames so `ls` sorts them, and a known status."""
    if not PLANS.is_dir():
        return []
    out = []
    for path in sorted(PLANS.glob("*.md")):
        rel = f"plans/{path.name}"
        if not PLAN_NAME_RE.match(path.name):
            out.append(f"{rel}: name must be YYYY-MM-DD-<ticket-or-slug>.md")
        fm = frontmatter(path.read_text())
        if fm is None:
            out.append(f"{rel}: missing or malformed frontmatter")
        elif fm.get("status") not in PLAN_STATUSES:
            out.append(f"{rel}: status must be one of {', '.join(sorted(PLAN_STATUSES))}")
    return out


def check_skill_frontmatter(root):
    """An unquoted ": " inside a frontmatter value makes YAML read it as a nested key."""
    out = []
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        fm = path.read_text().split("---\n")[1] if path.read_text().startswith("---\n") else ""
        for line in fm.splitlines():
            key, sep, value = line.partition(": ")
            value = value.strip()
            if sep and value and value[0] not in "\"'[{" and ": " in value:
                out.append(f"{path.relative_to(root)}: `{key}` has an unquoted \": \" — YAML will "
                           f"misread it; reword or quote the value")
    return out


def check_readme_skills(root):
    """README's skill table must match `ls skills/`. That list has drifted repeatedly."""
    readme, skills = root / "README.md", root / "skills"
    if not readme.exists() or not skills.is_dir():
        return []
    on_disk = {p.parent.name for p in skills.rglob("SKILL.md")}
    listed = set(re.findall(r"^\| `/(?:wiki:)?([a-z][a-z-]*)", readme.read_text(), re.M))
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
