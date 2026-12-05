---
name: work
description: Do a task — planning or code — using the wiki, verify what you lean on, then file what the work taught.
disable-model-invocation: true
---

# work

The task: $ARGUMENTS

The central loop. Read the wiki, check it against its source where you're about to rely on it, do
the work, then write down what the work taught. Where a page and its source disagree, the source
wins and the page gets rewritten.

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
     them in the code directly. Decisions with no code yet are checked with the user or the cited
     document.
   - `drift.py` exits 2 if a declared repo can't be read. Fix that before continuing — verification
     silently doing nothing is worse than having none.
   Done when every claim from step 1 is drift-checked or confirmed in code.

3. **Plan.** Anything more than a few steps → the plan goes in a task file,
   `tasks/YYYY-MM-DD-<ticket-or-slug>.md` from `_templates/task.md` (see `AGENTS.md`, "Tasks").
   Reuse the open one for this work if it exists. When the work has acceptance criteria, write them
   under `## Done when` as checks — a command, a test, an observable outcome — plus any constraint
   the implementer couldn't infer. Rules that must hold for every future change go on the
   `standards` hub instead. Append `- YYYY-MM-DD — planned X — next` to its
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
   Work shipped or abandoned → step 7. Otherwise done when `scripts/lint.py` reports 0 errors and
   the wiki is committed.

7. **Close the task** when the work ships or is abandoned:
   - Rewrite each finding still true after the change as a present-tense fact on its concept page;
     drop "proposed fix" wording. Delete findings the change made obsolete.
   - Acceptance criteria worth keeping become tests in the code; constraints that must keep holding
     become `standards` entries.
   - Set the task file's `status: shipped` (or `abandoned`) and fill `## Produced`. Check that
     nothing durable lives only in the task file. The file stays as a record.
   - Log it, lint to 0 errors, commit.

8. **Report**: the task outcome first, then every wiki file changed, one bullet each, redrawn pages
   first.

## Rules

- **File what you'd otherwise re-derive**, not everything you touched. A task that taught the wiki
  nothing is a valid outcome — say so rather than manufacturing pages.
- **If a reader could get it faster from the code, don't write it.** See `AGENTS.md`, "What not to
  write". This is where that rule is most often broken, because everything feels worth recording
  while it's fresh.
- **Don't clip the session.** The source already holds the truth; a transcript of how you read it
  is a derivative. Intent goes in `_log.md`'s `Wanted:` line.
- Placement is your call, from `AGENTS.md`'s tables. Ask the user only when *what* to record is
  unclear, never *where*.
