---
name: check
description: Checks a code change against the wiki — the standards hub (style, testing conventions, checklists), recorded gotchas on the touched code, and the open plan's acceptance criteria. Use when the user says "check this against the wiki", "does this conform", "check my changes with the wiki", or wants a standards pass before opening a PR. Read-only. Not for looking something up (that's /wiki:ask) and not a correctness review (that's /code-review).
argument-hint: "[path | commit range | PR number]"
disallowed-tools: Write, Edit, NotebookEdit
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(~/Documents/*/AGENTS.md), Read(~/Documents/*/ABOUT.md), Read(~/Documents/*/FILING.md), Read(~/Documents/*/wiki/**), Read(~/Documents/*/plans/**), Read(~/Documents/*/_templates/**), Bash(python3 */Documents/*/scripts/drift.py*), Grep, Glob, Agent, AskUserQuestion, Bash(git status*), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(git merge-base *), Bash(git rev-parse *), Bash(git symbolic-ref *), Bash(git -C * symbolic-ref *), Bash(git remote get-url *), Bash(git -C * show *), Bash(git -C * diff *), Bash(git -C * log *), Bash(gh pr diff *), Bash(gh pr view *)
---

# check

The change to check: $ARGUMENTS — a path, a commit range, or a PR number. Empty → the branch's
changes plus uncommitted work.

The rules always come from the wiki's `standards` hub, plus recorded gotchas on the touched code and
the open plan's `## Done when`. Every finding cites the page, rule, or criterion it breaks.
Read-only: nothing is written anywhere.

## Locate the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. Its first line
is the wiki's path, `<wiki>` below.

Run from inside the wiki → ask which code repo to check. Read the "Where it goes" section of
`<wiki>/FILING.md` (standards, plans, stubs).

## Steps

1. **Scope the change.** `git diff --stat $(git merge-base HEAD <base>)`, where `<base>` is
   `git symbolic-ref --short refs/remotes/origin/HEAD` (none → `origin/main` or `origin/master`),
   the full diff, and `git status`. Read changed hand-written files in full; mark generated ones
   (goldens, lockfiles, codegen). Name the modules, components and symbols touched.

2. **Load what applies.**
   - **Standards:** `wiki/hubs/standards.md`. Keep entries whose "Applies to" matches the diff; list the
     skipped ones in one line. Read each kept page; read external guides at their current version
     (`git -C <repo> show <base>:<path>`). No rules yet → say so, point the user to
     `FILING.md` "Where it goes" for how rules get added, and continue with gotchas and the plan.
   - **Gotchas:** grep the wiki for each touched module, component and symbol; read the notes that
     bear on the change. Skip stubs.
   - **Plan:** an open plan (`grep -l "^status: open" plans/*.md`) whose ticket or slug appears in
     the branch name → its `## Done when`. Several or no match → ask. No open plans → skip.

3. **Verify the pages you lean on** with drift (above) on their slugs. A `touched`/`symbol-gone` claim
   counts only once confirmed in current code; otherwise report it under **Wiki out of date**.

4. **Apply.**
   - Each kept rule against each hand-written hunk it covers. Many sources → one read-only
     subagent per source returning `file:line — rule (quoted) — what the code
     does`; verify each before reporting.
   - Each gotcha note against the diff.
   - Each `## Done when` criterion: met, missed, or can't judge by reading. Don't run checks; list
     their commands under **Next**. A criterion that conflicts with a standard or with how the code
     works → **plan out of date**, not a code finding.
   - A wiki claim the diff makes false → **Wiki out of date**.

## Output

```
# Check against the wiki: <topic>

Wiki: <path> · Standards: <n> applied (skipped: <names>) · Plan: <plans/file.md, last log date> | none

## Verdict
- Standards: conforms / almost / no — <main issue>
- Done when: <n> met / <n> missed / <n> unjudged | no plan

## Violations          <- standards entries broken
## Gotchas hit         <- the change walks into a recorded gotcha
## Done when           <- per criterion, with file:line; mark plan-out-of-date ones
## Wiki out of date    <- page — claim — what the code now does; suggest /wiki:work
## Next                <- lint, formatter, test targets, the plan's check commands
```

One bullet per finding: `file:line — problem — the page, rule, or criterion`. Omit empty sections.
No citation → not this skill's finding.
