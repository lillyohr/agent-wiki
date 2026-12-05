---
name: check
description: Check a code change against the wiki's standards — style guides, testing conventions, change checklists, recorded gotchas — before review. Use when the user says "check this against the wiki", "does this conform", "check my changes with the wiki", or wants a standards pass before opening a PR. Read-only; findings go to the chat. Not for looking something up in the wiki (that's /ask) and not a correctness review (that's /code-review).
allowed-tools: Read, Bash, Grep, Glob, Agent
---

# check

Scope: $ARGUMENTS (empty → the current branch's changes plus uncommitted work).

A light, read-only pass: does this change follow what the wiki says it must? The rule set is the
wiki's `standards` hub plus the gotchas recorded about the code the change touches, and — when the
work has an open task file — that task's `## Done when`. Every finding
cites the page or source it breaks. Finding bugs is not this skill's job — `/code-review` does that.

## Locate the wiki

This usually runs from inside a code repo, so the wiki's paths don't resolve relatively.

1. The current directory has `AGENTS.md` and `wiki/_index.md` → that's the wiki, and the change to
   check is in a code repo the user names.
2. Otherwise take the repo's top level (`git rev-parse --show-toplevel`) and its origin
   (`git remote get-url origin`), and search
   `grep -l "^repo:" ~/Documents/*/wiki/components/*.md` for a component page whose `repo:` is that
   path (with `~` expanded) or that `org/repo`.
   - One wiki matches → use it.
   - Several → ask which.
   - None → say no wiki covers this repo and ask which to use. Don't guess.

Use absolute paths into the wiki from here on. Read its `AGENTS.md` sections "Standards", "Tasks"
and "Stubs" before step 3.

## Steps

1. **Scope the change.** `git status`, `git diff --stat $(git merge-base HEAD origin/main)` (or
   `origin/master`), and the full diff, committed plus uncommitted. Read every changed hand-written
   file in full.
   Done when each changed file is marked hand-written or generated (goldens, lockfiles, codegen),
   and you can name the modules, components and key symbols touched.

2. **Load the rules.**
   - Read `wiki/hubs/standards.md`. Missing → say so, offer to create it, and continue with
     gotchas only. Never invent standards.
   - Keep the entries whose stated scope matches files in the diff; list the skipped ones in one
     line so the user can see the cut.
   - For each kept entry: a wiki page → read it. An external source (a style guide in the code
     repo) → read its current version: `git -C <repo> show origin/main:<path>`, plus any files it
     points to.
   - Gotchas: grep the wiki for each touched module, component and key symbol
     (`grep -ril "<symbol>" <wiki>/wiki/`) and read the `insight` and `mechanism` pages that bear
     on the change. Skip `status: stub` pages; they make no claims.
   - The task: an open task file (`grep -l "^status: open" <wiki>/tasks/*.md`) whose ticket or slug
     appears in the branch name. One match → read its `## Done when`. Several, or open tasks but
     no match → ask which, if any. No open tasks → skip this. Never guess.
   Done when you can list every rule, gotcha and acceptance criterion you'll apply.

3. **Verify what you lean on.** `<wiki>/scripts/drift.py <slug> …` on the code-citing pages from
   step 2. A claim from a `touched` or `symbol-gone` page counts only after you've confirmed it in
   the current code; one you can't confirm goes under **Wiki out of date** or is dropped.

4. **Apply the rules.** Every kept rule against every hand-written hunk it covers.
   - Many sources → fan out: one subagent per source (`model: "haiku"`), given the source path,
     the changed hand-written files, and: *"Apply every rule in this source to every changed hunk.
     Return violations as `file:line — rule (quoted) — what the code does instead`. Read-only."*
     Verify each returned violation against the code yourself before reporting it.
   - Where the diff makes a wiki claim false, that's **wiki out of date**: a finding about the wiki,
     not the code.
   - Each `## Done when` criterion: the diff addresses it, misses it, or can't be judged by reading.
     Don't run the checks; list their commands under **Next**. A criterion that conflicts with a
     standards entry or with how the code actually works is **task out of date**, not a code
     finding — the task is intent, not truth.
   Done when each kept rule is a finding or "conforms", each gotcha page has been checked against
   the diff, and each criterion has a status.

5. **Report** in the format below.

## Output

```
# Check against the wiki: <short topic>

Wiki: <path> · Standards applied: <n> (skipped: <names, one line>)
Task: <tasks/file.md, last work-log date> | none

## Verdict
- Conforms to standards? yes / no / almost
- Done when: <n> met / <n> missed / <n> unjudged | no task
- Main issue:

## Violations
## Gotchas hit
## Test conventions
## Done when (tasks/<file>)
## Wiki out of date
## Next
```

- **Violations** — breaks a `standards` entry.
- **Gotchas hit** — the change walks into something an `insight` or `mechanism` page records.
- **Test conventions** — tests missing or shaped against what the standards say.
- **Done when** — each criterion: met / missed / can't judge by reading, with `file:line`. A
  criterion the task got wrong is marked **task out of date**.
- **Wiki out of date** — `page.md — claim — what the code now does`. Suggest `/wiki:work` to
  rewrite it.
- **Next** — concrete commands: lint, formatter, the test targets for the touched packages.

## Rules

- Each finding is one bullet: `file:line — the problem — the page or source rule it breaks`.
- **Every finding cites its standard.** No citation → not this skill's finding. Leave it out, or
  mention once that `/code-review` covers general correctness.
- Omit empty sections. State findings directly; if evidence is missing, say what would confirm it.
- **Read-only.** Nothing is written to the code repo, the wiki, or the task file. Updating the wiki is
  `/wiki:work`'s job, run when the user asks.
