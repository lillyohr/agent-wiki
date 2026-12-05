---
name: work
description: Do a task — planning or code — using the wiki, verify the pages it relies on, then file what the work taught. Use for any real task in a project this wiki covers.
disable-model-invocation: true
---

# work

The task: $ARGUMENTS

## Steps

1. **Orient.** Read `ABOUT.md` (missing → set it up per `AGENTS.md`, then continue), `_index.md`,
   the relevant hubs, and grep by module, symbol and tag.
   Done when you can name the 1–5 pages you'll rely on and the claims you'll act on.

2. **Verify those claims.** `python3 scripts/drift.py <slug>…`
   - `fresh`/`moved` → rely on it.
   - `touched`/`symbol-gone` → read the hunks and the current code; re-pin and bump `verifiedOn`,
     or mark the claim wrong and rewrite it when you file. Several pages → one read-only subagent
     each (`model: "haiku"`), returning `still-true` / `claim-changed` (with `file:line`) /
     `unsure`.
   - No cited lines, or a decision with no code yet → check against the code, document, or user.
   - `status: draft` or stub → not evidence until checked.
   - Exit 2 (a repo can't be read) → fix that first.

3. **Plan.** More than a few steps → `plans/YYYY-MM-DD-<ticket-or-slug>.md` from
   `_templates/plan.md`, or the open plan for this work if one exists. Acceptance criteria go under
   `## Done when` as checks (a command, a test, an observable outcome) plus constraints the
   implementer couldn't infer. A small task → plan in the chat.

4. **File before acting** what step 2 corrected or taught, per `FILING.md`. Nothing new →
   skip.

5. **Do the task.** With a plan, add a `## Work log` line at each milestone and each dead end.

6. **File after acting** what the work revealed: gotchas hit, claims the code contradicted,
   mechanisms understood, contracts between components. A correction the user gave that should
   apply to every future change ("we always X", "never Y here") → a rule note from
   `_templates/rule.md` citing `user:YYYY-MM-DD`, linked from `standards`. Each page filed goes under the plan's
   `## Produced`. Nothing worth re-deriving → file nothing and say so.

7. **Close the plan** when the work ships or is abandoned:
   - Findings still true → present-tense facts on their concept pages, without "proposed fix"
     wording. Findings the change made obsolete → delete.
   - Acceptance criteria worth keeping → tests in the code. Rules that must keep holding →
     `standards` entries.
   - `status: shipped` (or `abandoned`), `## Produced` complete, nothing durable left only in the
     plan.

8. **Lint** to 0 errors, commit, and **report**: the task outcome, then every wiki file changed, one
   bullet each, redrawn pages first.
