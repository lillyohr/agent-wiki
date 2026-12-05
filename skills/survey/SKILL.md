---
name: survey
description: Do a task in the codebase using the wiki, verify what you lean on, then file what the work taught.
disable-model-invocation: true
---

# survey

The task: $ARGUMENTS

The central loop. Read the wiki, check it against the code where you're about to rely on it, do the
work, then write down what the work taught. Where the wiki and the code disagree, the code wins and
the page gets rewritten.

**Read `AGENTS.md` in full before your first filing pass.** It is the schema and it changes. Its
"Filing" section is canonical and is not restated here.

## Steps

1. **Orient.** Read `wiki/_index.md` and `_tags.md`, follow the hubs, and grep by module,
   symbol and tag for the pages this task leans on. Read them.
   Done when you can list the 1–5 pages you'll rely on and the specific claims you'll act on.

2. **Verify exactly those claims.** `scripts/drift.py <slug> <slug> …`
   - `fresh` / `moved` → the cited lines are unchanged; rely on the page.
   - `touched` / `symbol-gone` → read the printed hunks and the current code. Then either re-pin
     the commit and line ranges and bump `verifiedOn`, or treat the claim as wrong and redraw it
     when you file. With several pages to check, fan out: one subagent per page
     (`model: "haiku"`, read-only), each returning `still-true` / `claim-changed` (with the
     corrected claim and `file:line` evidence) / `unsure`, plus current line ranges.
   - A page with `status: draft`, or past its `volatility` budget, is not evidence until checked.
   - Claims citing no lines ("there are no terminal states anywhere") are invisible to drift. Check
     them in the code directly.
   - `drift.py` exits 2 if a declared repo can't be read. Fix that before continuing — verification
     silently doing nothing is worse than having none.
   Done when every claim from step 1 is drift-checked or confirmed in code.

3. **Plan.** Anything more than a few steps → the plan goes in a task file,
   `tasks/YYYY-MM-DD-<ticket-or-slug>.md` from `_templates/task.md` (see `AGENTS.md`, "Tasks").
   Reuse the open one for this work if it exists. Append `- YYYY-MM-DD — planned X — next` to its
   `## Work log`. A small task → plan in the chat. Never put the plan in `wiki/`.

4. **File before acting.** Anything you now understand that the wiki lacks — including the re-pins
   and redraws from step 2 — gets filed now, per `AGENTS.md`. This protects the understanding if the
   task is interrupted, which is the single most common way it gets lost. Nothing new → step 5.

5. **Do the task.** With a task file, append a `## Work log` line at each milestone *and each dead
   end*. A dead end you don't record is one you'll walk into again.

6. **File after acting.** What doing it revealed: gotchas hit, claims the code contradicted,
   mechanisms now understood, contracts between components you had to discover. Each page filed
   gets a line under the task file's `## Produced`.
   A hypothesis you ruled out is an `insight`, not discarded narrative.
   Ticket shipped → follow "When a ticket ships" in `AGENTS.md`.
   Done when `scripts/lint.py` reports 0 errors and the wiki is committed.

7. **Report**: the task outcome first, then every wiki file changed, one bullet each, redrawn pages
   first.

## Rules

- **File what you'd otherwise re-derive**, not everything you touched. A task that taught the wiki
  nothing is a valid outcome — say so rather than manufacturing pages.
- **If a reader could get it faster from the code, don't write it.** See `AGENTS.md`, "What not to
  write". This is where that rule is most often broken, because everything feels worth recording
  while it's fresh.
- **Don't clip the session.** The code is already the source of truth; a transcript of how you read
  it is a derivative. Intent goes in `_log.md`'s `Wanted:` line.
- Placement is your call, from `AGENTS.md`'s tables. Ask the user only when *what* to record is
  unclear, never *where*.
