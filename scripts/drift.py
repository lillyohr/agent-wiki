#!/usr/bin/env python3
"""Map drift: which notes' cited code changed since the commit they were verified against.

Usage: drift.py [slug ...]        # no slugs = full sweep, prints only non-fresh notes
Env:   CODE_REPO  (default ~/repos/your-code-repo — set this to your actual checkout)
       DRIFT_BASE (default origin/master) — never fetched here; run `git fetch` yourself.
       DRIFT_EXTS (default below) — regex alternation of file extensions to treat as code,
                  e.g. "py|ts|tsx|go|rs|hs"

Per citation: fresh (file unchanged), moved (file changed, cited lines untouched),
touched (a changed hunk overlaps the cited lines, or file changed and no lines were cited).
Symbols named in backticks that existed at the note's commit but not at base are `symbol-gone`.
Advisory only: always exits 0 unless the repo/base can't be read.
"""
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

WIKI = Path(__file__).resolve().parent.parent / "wiki"
REPO = Path(os.environ.get("CODE_REPO", "~/repos/your-code-repo")).expanduser()
BASE = os.environ.get("DRIFT_BASE", "origin/master")
EXTS = os.environ.get(
    "DRIFT_EXTS",
    r"(?:py|js|jsx|ts|tsx|go|rb|rs|java|kt|c|cc|cpp|h|hpp|cs|php|swift|scala|hs|sql|"
    r"yaml|yml|json|toml|sh|nix)",
)
# Any GitHub blob/tree URL, regardless of org/repo — the note may cite a different repo than
# CODE_REPO points at locally.
URL_RE = re.compile(
    r"https://github\.com/[^/\s]+/[^/\s]+/(?:blob|tree)/([0-9a-f]{7,40})/"
    r"([^)\s#>]+)(?:#L(\d+)(?:-L(\d+))?)?")
BARE_RE = re.compile(r"(?<![\w/.-])((?:[\w-]+|\.\.\.)(?:/(?:[\w.-]+|\.\.\.))*\." + EXTS + r")(?::([\d][\d,\s-]*\d|\d))?")
LINES_CELL_RE = re.compile(r"^\*{0,2}[\d][\d,\s-]*\*{0,2}$")
SYMBOL_RE = re.compile(r"`([A-Za-z_][\w']*(?:\.[A-Za-z_][\w']*)*)`")
RANK = {"fresh": 0, "unverifiable": 0, "moved": 1, "touched": 2}
MAX_HUNK_LINES = 30


def git(*args, check=True):
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def parse_ranges(spec):
    """'251-281' / '26,52' / '45, 287' -> [(251,281)] / [(26,26),(52,52)]."""
    out = []
    for part in re.split(r"[,\s]+", (spec or "").strip("* ")):
        m = re.match(r"^(\d+)(?:-(\d+))?$", part)
        if m:
            s = int(m.group(1))
            out.append((s, int(m.group(2) or s)))
    return out


def frontmatter(text):
    fm = {}
    if text.startswith("---\n"):
        for line in text[4:text.find("\n---", 4)].splitlines():
            m = re.match(r"^([A-Za-z]+):\s*(.*)$", line)
            if m:
                fm[m.group(1)] = m.group(2).strip()
    return fm


def extract(text):
    """Return (url_cites, bare_cites); each cite = (commit|None, path, ranges)."""
    urls = []
    for m in URL_RE.finditer(text):
        s, e = m.group(3), m.group(4)
        urls.append((m.group(1), m.group(2), [(int(s), int(e or s))] if s else []))
    stripped = URL_RE.sub(" ", text)
    bare = []
    for line in stripped.splitlines():
        cells = [c.strip().strip("`") for c in line.split("|")] if line.lstrip().startswith("|") else None
        if cells:  # file-map table row: path cell, line numbers in a later cell
            for i, cell in enumerate(cells):
                m = BARE_RE.fullmatch(cell)
                if m:
                    ranges = parse_ranges(m.group(2))
                    for later in cells[i + 1:]:
                        if not ranges and LINES_CELL_RE.match(later):
                            ranges = parse_ranges(later)
                    bare.append((None, m.group(1), ranges))
            continue
        for m in BARE_RE.finditer(line):
            bare.append((None, m.group(1), parse_ranges(m.group(2))))
    return urls, bare


class Repo:
    def __init__(self):
        self._trees, self._changes, self._full, self._blobs = {}, {}, {}, {}

    def blob(self, sha, path):
        if (sha, path) not in self._blobs:
            r = subprocess.run(["git", "-C", str(REPO), "show", f"{sha}:{path}"], capture_output=True, text=True)
            self._blobs[(sha, path)] = r.stdout if r.returncode == 0 else None
        return self._blobs[(sha, path)]

    def full(self, sha):
        if sha not in self._full:
            self._full[sha] = git("rev-parse", "--verify", "-q", f"{sha}^{{commit}}", check=False).strip() or None
        return self._full[sha]

    def tree(self, sha):
        if sha not in self._trees:
            self._trees[sha] = git("ls-tree", "-r", "--name-only", sha).splitlines()
        return self._trees[sha]

    def changes(self, sha):
        """old path -> (status, new path) for everything that differs between sha and BASE."""
        if sha not in self._changes:
            out = {}
            for line in git("diff", "--name-status", "-M", sha, BASE).splitlines():
                parts = line.split("\t")
                st = parts[0][0]
                out[parts[1]] = (st, parts[2] if st in "RC" and len(parts) > 2 else parts[1])
            self._changes[sha] = out
        return self._changes[sha]

    def hunks(self, sha, old, new):
        diff = git("diff", "-w", "-U0", "-M", sha, BASE, "--", old, new)
        hunks, cur = [], None
        for line in diff.splitlines():
            m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@", line)
            if m:
                cur = [int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1), [line]]
                hunks.append(cur)
            elif cur and line[:1] in "+- " and not line.startswith(("+++", "---")):
                cur[2].append(line)
        return hunks


def resolve(repo, sha, ref, context_paths, tags):
    """Resolve a bare/abbreviated path against the tree at sha. Returns (path|None, note)."""
    parts = [p.strip("/") for p in ref.split("...")]
    tree = repo.tree(sha)
    if len(parts) == 1 and ref in tree:
        return ref, ""
    head, tail = parts[0], parts[-1]
    cands = [p for p in tree
             if (p == tail or p.endswith("/" + tail))
             and (not head or len(parts) == 1 or p.startswith(head + "/"))
             and all(mid in p for mid in parts[1:-1])]
    if len(cands) == 1:
        return cands[0], ""
    if not cands:
        return None, "not found"

    # a tag like `payments-api` should help match a dir like `PaymentsApi`
    tag_tokens = set()
    for t in tags:
        tag_tokens |= set(t.split("-")) | {t.replace("-", "")}

    def score(p):
        dirs = p.split("/")[:-1]
        prefix = max((len(os.path.commonprefix([dirs, c.split("/")[:-1]])) for c in context_paths), default=0)
        return prefix + sum(1 for d in dirs if d.lower() in tag_tokens or d.lower() + "s" in tag_tokens)

    ranked = sorted(cands, key=score, reverse=True)
    if score(ranked[0]) > score(ranked[1]):
        return ranked[0], "inferred"
    return None, f"ambiguous ({len(cands)} candidates)"


def check_cite(repo, sha, path, ranges):
    st, new = repo.changes(sha).get(path, (None, path))
    if st is None:
        return "fresh", []
    if st == "D":
        return "touched", ["file deleted"]
    if not ranges:
        return "touched", [f"file changed ({'renamed → ' + new if st == 'R' else 'no line range cited'})"]
    hits = []
    for a, b, lines in repo.hunks(sha, path, new):
        lo, hi = (a, a) if b == 0 else (a, a + b - 1)
        for s, e in ranges:
            if (b == 0 and s <= a < e) or (b and lo <= e and hi >= s):
                hits.append("\n".join(lines[:MAX_HUNK_LINES]) + ("\n…" if len(lines) > MAX_HUNK_LINES else ""))
                break
    return ("touched", hits) if hits else ("moved", [])


def gone_symbols(repo, cites, symbols):
    """Symbols present in a cited file at its commit but absent from that file (post-rename) at BASE."""
    gone = []
    for sym in sorted(symbols):
        pat = re.compile(r"(?<![\w'])" + re.escape(sym) + r"(?![\w'])")
        before = [(sha, p) for sha, p in cites if pat.search(repo.blob(sha, p) or "")]
        if before and not any(pat.search(repo.blob(BASE, repo.changes(sha).get(p, (None, p))[1]) or "")
                              for sha, p in before):
            gone.append(sym)
    return gone


def is_symbol(tok):
    tok = tok.split(".")[-1]
    return len(tok) >= 5 and ("_" in tok or sum(c.isupper() for c in tok[1:]) >= 1 and tok[0].isalpha()
                              and not tok.isupper())


def main(argv):
    try:
        base_age = git("log", "-1", "--format=%h (%cr)", BASE).strip()
    except RuntimeError as e:
        print(f"cannot read {BASE} in {REPO}: {e}", file=sys.stderr)
        return 2
    slugs = [a[:-3] if a.endswith(".md") else a for a in argv]
    files = [WIKI / f"{s}.md" for s in slugs] if slugs else sorted(WIKI.glob("*.md"))
    missing = [f.name for f in files if not f.exists()]
    if missing:
        print(f"no such note: {', '.join(missing)}", file=sys.stderr)
        return 2

    repo = Repo()
    print(f"base {BASE} = {base_age} in {REPO}  (not fetched by this script)\n")
    results = []
    for f in files:
        text = f.read_text()
        fm = frontmatter(text)
        tags = {t.strip().lower() for t in fm.get("tags", "").strip("[]").split(",")}
        urls, bare = extract(text)
        src = repo.full(fm["sourceCommit"]) if fm.get("sourceCommit") else None
        url_shas = [repo.full(s) for s, _, _ in urls]
        note_sha = src or next((s for s in url_shas if s), None)
        cites, notes_out = [], []
        for (s, p, r), full in zip(urls, url_shas):
            if not full:
                notes_out.append(f"commit-missing {s} for {p}")
            elif p.endswith("/"):
                pass  # directory links: too coarse to track
            else:
                cites.append((full, p, r, p))
        context = [p for _, p, _, _ in cites] + [p for _, p, _ in bare if "/" in p and "..." not in p]
        if bare and not src:
            notes_out.append(f"{len(bare)} bare refs but no sourceCommit — untracked")
        elif bare:
            for _, ref, r in bare:
                path, how = resolve(repo, src, ref, context, tags)
                if path:
                    cites.append((src, path, r, ref + (" (inferred)" if how else "")))
                else:
                    notes_out.append(f"unresolved {ref}: {how}")
        seen, lines, worst = set(), [], "unverifiable" if not cites else "fresh"
        for sha, path, r, label in cites:
            key = (sha, path, tuple(r))
            if key in seen:
                continue
            seen.add(key)
            status, detail = check_cite(repo, sha, path, r)
            if RANK[status] > RANK[worst]:
                worst = status
            if status != "fresh":
                rng = ",".join(f"{a}-{b}" if a != b else str(a) for a, b in r)
                lines.append(f"  {status:8} {label}{':' + rng if rng and ':' not in label else ''}")
                lines.extend("    " + d.replace("\n", "\n    ") for d in detail)
        syms = {m.split(".")[-1] for m in SYMBOL_RE.findall(text) if is_symbol(m)}
        gone = gone_symbols(repo, {(sha, path) for sha, path, _, _ in cites}, syms)
        results.append([f.stem, fm, worst, lines, notes_out, note_sha, gone])

    counts = defaultdict(int)
    for res in results:
        slug, fm, worst, lines, notes_out, sha, gone = res
        if gone:
            lines.append(f"  symbol-gone {', '.join(gone)}")
            worst = "touched"
        counts[worst] += 1
        if slugs or worst in ("moved", "touched") or notes_out:
            print(f"== {slug}  [{worst}]  verifiedOn {fm.get('verifiedOn', '?')}, "
                  f"commit {(sha or 'none')[:8]}")
            for line in lines + [f"  note     {n}" for n in notes_out]:
                print(line)
            print()
    print("summary: " + ", ".join(f"{k} {counts[k]}" for k in ("touched", "moved", "fresh", "unverifiable")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
