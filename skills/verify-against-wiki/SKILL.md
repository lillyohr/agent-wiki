---
name: verify-against-wiki
description: Check local code changes against what the wiki records and the style sources it names.
disable-model-invocation: true
allowed-tools: Bash, Read, Grep, Glob, Agent
---

# verify-against-wiki

**Code mode** (see `AGENTS.md`, "Code mode"). Second-class by design.

Skeptical, read-only review of the current changes against two standards:

1. **The wiki** — mechanisms, conventions, environment gotchas and testing patterns recorded in
   `agent-wiki/`, plus any wiki claim the change makes false.
2. **Style** — whatever style or convention sources the wiki's hubs name (a `style` or `conventions`
   hub listing authoritative docs, linters, or house-rule files), plus any page tagged with the
   relevant language or framework.

General correctness review is a separate concern (`/code-review`). This checks the change against
what is already written down. **Findings go to the chat; files stay untouched.**

Run from inside the repo under review, or point at it explicitly.

**Locating the wiki.** This skill runs outside the fieldnotes repo, so its paths don't resolve
relatively. Set `COMMONPLACE` to the repo root, or find it once at the start
(`ls ~/Documents/fieldnotes/AGENTS.md` or wherever it lives) and use absolute paths throughout.
Every `agent-wiki/…` and `scripts/…` path below is relative to that root.

## Steps

1. **Scope the change.** `git status`, `git diff --stat $(git merge-base HEAD origin/HEAD)`, and the
   full diff — committed on the branch plus uncommitted. Read every changed hand-written file in
   full. Done when you can classify each changed file as hand-written or generated, and name the
   modules touched.

2. **Wiki pass.**
   - Find the pages that bear on the change: `agent-wiki/_index.md` → hubs, then
     `grep -ril "<module|symbol>" agent-wiki/` for every module, feature and key symbol from step 1.
     Read them. If the wiki has a change-checklist page, apply every item to the diff.
   - Run `scripts/drift.py <slug>…` on the code notes among them. A claim from a `touched` note
     counts only once you've confirmed it in the current code. A `status: draft` page is not a
     standard — say so rather than enforcing it.
   - Apply every gotcha in the `insight` pages you read, and every pattern under a `testing` hub if
     one exists, to the code and tests it concerns.
   - Where the diff makes a wiki claim false, record it as **wiki out of date** — a finding about
     the wiki, not the code.
   Done when every relevant checklist item and insight page has been checked against the diff.

3. **Style pass.**
   - Find the style or conventions hub if one exists (`grep -rl "^type: hub" agent-wiki/hubs/`,
     matched by title). For each source it names, read the *current* version from the repo, not a
     pinned one: `git show origin/HEAD:<path>`. Also read every page tagged with the relevant
     language or framework.
   - With several sources, fan out: one subagent per source (`model: "haiku"`), each given the
     source path, the changed hand-written files, and: *"Apply every rule in this source to every
     changed hunk. Return violations as `file:line — rule (quote it) — what the code does instead`.
     Read-only."* Verify each returned violation yourself before reporting it.
   - No style hub exists → skip this pass and say so. Don't invent style rules.

4. **Report** in the format below.

## Output format

```
# Verify against wiki: <short topic>

## Verdict
- Conforms? yes / no / almost
- Main risk:

## Blocking
## Concerns
## Wiki out of date
## Style violations
## Test gaps
## Questions
## Next verification step
```

- **Blocking** — violations of a documented rule that break behaviour.
- **Wiki out of date** — `page.md — the claim — what the code now does`. Offer `/ingest` to redraw
  it; don't redraw it here.
- **Style violations** — cite the source and quote the rule for each.
- **Next verification step** — the concrete commands this project uses to typecheck, test and lint
  the changed files. Pull them from the project's own docs or wiki pages; ask rather than guess.

## Rules

- Each bullet is one sentence: `file:line — the problem — the page or rule it breaks.`
- **Every finding cites its standard.** A finding with no citation belongs in a general code review,
  not here.
- State findings directly. If evidence is missing, say what would confirm it.
- Omit sections with no findings.
- Read-only: nothing is written, in the repo or the wiki.
