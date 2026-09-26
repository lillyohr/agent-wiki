---
name: verify-against-wiki
description: Check local codebase changes against the wiki map and the style sources it names.
disable-model-invocation: true
allowed-tools: Bash, Read, Grep, Glob, Agent
---

# verify-against-wiki

Skeptical, read-only review of the current changes against two standards:

1. **The map**: mechanisms, conventions, environment/tooling gotchas, and testing patterns
   recorded in the wiki at `<WIKI_ROOT>`, plus any wiki claim the change makes false.
2. **Style**: whatever style/convention sources your project's hubs name (e.g. a `style` or
   `conventions` hub note listing authoritative style docs, linters, or house-rule files), plus
   any note tagged with the relevant language/framework.

The code is the **territory**; the wiki is the **map**. Findings go to the chat; files stay
untouched. General correctness review is a separate concern (e.g. `/code-review`) — this skill
checks the change against what the map and the named style sources say.

## Steps

1. **Scope the change.** In the repo (the current directory if it is `<CODE_REPO>`, else
   `<CODE_REPO>`):
   `git status`, `git diff --stat $(git merge-base HEAD origin/master)`, and the full diff
   (committed on the branch plus uncommitted). Read every changed hand-written file in full.
   Done when you can list each changed file as hand-written or generated (goldens, lockfiles), and
   name the modules/subsystems touched.

2. **Map pass.**
   - Find the notes that bear on the change: `<WIKI_ROOT>/wiki/_index.md` → hubs, and
     `grep -il "<module|symbol>" <WIKI_ROOT>/wiki/*.md` for every module, feature, and key symbol
     from step 1. Read them. If a change-checklist note exists for this project (check hubs for
     one), apply every item of it to the diff.
   - Run `<WIKI_ROOT>/scripts/drift.py <slug>…` on those notes. A claim from a `touched` note
     counts only after you've confirmed it in code.
   - Apply every gotcha in the `insight` notes you read and every pattern under the `testing` hub
     (if one exists) to the code and tests it concerns.
   - Where the diff makes a wiki claim false, record it as **map out of date**: a finding about the
     wiki, not the code.
   Done when every relevant checklist item and insight note has been checked against the diff.

3. **Style pass.**
   - Find the project's style/conventions hub (if one exists — `grep -l "type: hub" wiki/*.md`,
     matched by title). For each source it lists, read the *current* version from the repo, not a
     pinned one, e.g. `git show origin/master:<path>`. Also read every note tagged with the
     relevant language/framework.
   - With many sources, fan out: one Agent subagent per source (`model: "haiku"`), each given
     the source file path, the list of changed hand-written files, and the instruction:
     *"Apply every rule in this source to every changed hunk. Return violations as `file:line —
     rule (quote it) — what the code does instead`. Read-only."* Verify each returned violation
     against the code before reporting it.
   - No style hub exists yet → skip this pass and say so; don't invent style rules.
   Done when every rule in every named source has been applied to every hand-written hunk.

4. **Report** in the format below.

## Output format

```
# Verify against wiki: {short topic}

## Verdict
- Conforms? yes / no / almost
- Main risk:

## Blocking (map)
## Concerns (map)
## Map out of date
## Style violations
## Test gaps (testing hub)
## Questions
## Next verification step
```

- **Blocking (map)**: violations of a documented rule that break behaviour.
- **Map out of date**: `note.md — claim — what the code now does`. Suggest `/chart` to redraw it.
- **Style violations**: cite the source and the rule for each.
- **Next verification step**: the concrete commands this project uses to typecheck, test, and
  lint the changed files (pull these from the project's own docs/hubs if named there; otherwise
  ask rather than guess).

## Rules

- Each bullet is one sentence: `file:line — the problem — the wiki note or style rule it breaks.`
- Every finding cites its standard: a wiki note slug or a style source and its rule. A finding
  without a citation belongs in a general code-review pass, not here.
- State the finding directly. If evidence is missing, say what would confirm it.
- Omit sections with no findings.
- Read-only: output stays in the chat.

Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if the `id` parameter happens to be undefined, which might not be handled correctly."
Good: "auth.ts:42 — `updateUser` doesn't guard against `id` being undefined; crashes on the anonymous-user path."
