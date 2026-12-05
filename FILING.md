# Filing — how pages get written

Read this before writing or changing any page in `wiki/`. `AGENTS.md` says what goes where; this
says how. Page shapes are in `_templates/`; the log format is in the header of `wiki/_log.md`.

## Procedure

`/wiki:work`, `/wiki:ingest`, `/wiki:ask` and `/wiki:audit` run it; so does any agent filing outside
a skill.

1. **Name the claims.** One line each, atomic, present tense.
2. **Find the neighbours.** `_index.md`, hubs, grep. Read every page on the same concept,
   component, or code path; mark each claim as extending, contradicting, or untouched.
3. **Contradiction pass.** Name every page each claim makes false, and any doc touching the claim
   that disagrees with the code. Nothing contradicted → say so in one line.
4. **Rewrite, then add.** Contradicted page → rewrite its title, direct answer and body (a
   "redraw", logged as `Redrawn:`). Same claim → fold it in. New idea → a new page from
   `_templates/`.
5. **Cross-component pass.** A claim about what one component relies on from another links the page
   for the other side, creating it as a stub if needed: *if that changes, this breaks*.
6. **Update the neighbourhood.** Reciprocal `## Related` links; re-read neighbours' titles and
   descriptions; link new pages from a hub, or `_index.md` until the topic has one; bump
   `updatedOn`.
7. **Log it.** One `_log.md` entry. Open plan → a `## Work log` line and the pages under
   `## Produced`.
8. **Lint and commit.** `python3 scripts/lint.py` to 0 errors; pre-commit (`.pre-commit-config.yaml`) blocks
   a commit that fails.
9. **Report** every file changed, one bullet each, redrawn pages first.

## Page format

**Frontmatter fields** (`_templates/` has the shape of each type; `_templates/examples/` has a
finished note and component page to match):
- `title` — the claim as a sentence; components are named instead.
- `description` — the question the page answers.
- `tags` — registered in `wiki/_tags.md`. Propose a new tag to the user rather than adding one.
- `updatedOn` — every edit.
- `status` — `draft` or `stub`; omit when settled.
- `volatility` — `timeless | slow | fast`; every type except hubs and stubs.
- `verifiedOn` — the last date the claim was checked against its source (code, document, or the
  user); omit if timeless. On a procedure, the last date it was run. Never a guess.
- Provenance, at least one: `repo` (path or org/repo; required when citing code), `sourceCommit`
  (required when bare `file:line` refs appear), `sources` (document URLs, `user:YYYY-MM-DD`),
  `derivedFrom` (pages a synthesis came from).

**Writing:**
- **Atomic.** One idea per page; if it needs two titles, split it. Two pages that only make sense
  together → merge. Past ~200 lines, check for two ideas (hubs and lookup tables excepted).
- **Title states the claim** ("The thumbnail cache is not cleared when an image is replaced"), not
  the topic ("Thumbnails").
- **Filename** is the title in kebab-case, prefixed with the subsystem when that scopes it:
  `thumbs-cache-is-not-cleared-on-replace.md`.
- **Direct answer first:** 1–3 sentences a reader can stop after.
- **Self-contained:** readable cold from grep; link concepts inline rather than re-explaining them.
- **Last section is `## Related`:** `[slug](../notes/slug.md) — why to follow it`.

**Linking:**
- Between pages: relative links, `[text](../notes/slug.md)`. No `[[wikilinks]]`.
- Every link resolves; a page worth linking is worth creating, as a stub if need be.
- Pages in `wiki/` never link into `plans/` or `user-docs/`.
- Code: commit-pinned URLs, `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. Bare
  `path/File.ext:line` only with `repo` and `sourceCommit` set, always the full repo path.
