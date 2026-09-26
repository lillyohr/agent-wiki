---
name: survey
description: Do a task in the codebase using the wiki map, then chart what the territory taught.
disable-model-invocation: true
---

# survey

The task: $ARGUMENTS

The wiki at `<WIKI_ROOT>` is the **map**; `<CODE_REPO>` is the **territory**. A survey reads the
map, checks it against the territory where you are about to rely on it, does the task, and
redraws the map. When map and territory disagree, the territory wins and the map gets redrawn.

`<WIKI_ROOT>/AGENTS.md` is the source of truth for note shape (types, frontmatter, titles, links,
tags). Read it in full before your first chart pass; it changes.

**Wiki-only tasks.** When the task is to record something in the wiki ("update the testing doc",
"log what we finished"), the work is already done in the territory. Go straight to
[Charting](#charting) and run it once. Placement is your call, made from
[Where it goes](#where-it-goes). Ask the user only when *what* to record is unclear, never *where*.

## Steps

1. **Orient.** Read `<WIKI_ROOT>/wiki/_index.md`, follow its hubs, and grep by tag
   (`grep -l "tags:.*<tag>" wiki/*.md`) to find the notes this task leans on. Read them.
   Done when you can list the 1–5 notes you will rely on and the specific claims you'll act on.

2. **Check drift** on exactly those notes:
   `<WIKI_ROOT>/scripts/drift.py <slug> <slug> …`
   - `fresh` / `moved` → the cited lines are unchanged; rely on the note.
   - `touched` or `symbol-gone` → dispatch one subagent with the Agent tool,
     `model: "haiku"`, `subagent_type: "general-purpose"`, prompt containing: the note paths, the
     full drift output, the repo path, and this instruction — *"For each touched note, read the
     printed hunks and the current code at `origin/master`. Return per note: `still-true` or
     `claim-changed` (the corrected claim, with file:line evidence at origin/master) or `unsure`
     (why). Also return the current line range at origin/master for every cited range. Read-only:
     edit nothing."*
   - Act on the verdicts: `still-true` → re-pin that note's commits and line ranges to
     `git -C <CODE_REPO> rev-parse origin/master`, bump `verifiedOn`.
     `claim-changed` → the territory wins: work from the corrected claim; redraw the note when you
     chart. `unsure` → check the code yourself and decide.
   - Unresolved refs, and claims that cite no lines (e.g. "no terminal states anywhere"): verify
     directly in code any such claim you are about to act on.
   Done when every claim from step 1 is either drift-checked or verified in code.

3. **Plan.** Ticket work → the ticket's `type: question` note in the wiki holds the plan: create it
   if absent (`AGENTS.md`, "Where new knowledge goes"), write the approach, and append
   `- YYYY-MM-DD — planned X — next` to its `## Work log`. Untracked work → plan in the chat only.

4. **Chart before acting** (see [Charting](#charting)) anything you now understand that the map
   lacks, including re-pins and redraws from step 2. This protects the understanding if the task
   is interrupted. Nothing new → go to step 5.

5. **Do the task** in the territory. For ticket work, append a work-log line to the question note
   at each milestone and each dead end.

6. **Chart after acting** (see [Charting](#charting)) what doing the task revealed: gotchas hit,
   claims the code contradicted, mechanisms now understood, ticket status changes.
   Done when `lint.py` reports 0 errors and the wiki commit is made.

7. **Report**: the task outcome first, then every wiki file changed, one bullet each
   (`` `note.md` — what changed; why it went there ``), redrawn notes (contradictions) first.

## Charting

Charting is **capture**, not summary: chart only what the map lacks or has wrong: a non-obvious
claim, a gotcha, a corrected fact, a mechanism.

### Where it goes

| What you're recording | Where |
| --- | --- |
| **What was done**: changes made, work finished | one row in `wiki/_work-log.md`. Ticket work also gets a line in the ticket's question note `## Work log`. |
| **Which notes changed and how**: new/extended/redrawn/deleted | one row in `wiki/_doc-changelog.md` |
| **What is now true or was learned**: a mechanism, gotcha, test pattern, convention | an atomic note (usually `insight`), linked from its topic's hub |
| **A doc the user names** ("the testing doc", "the deploy notes") | that topic's hub: `grep -l "type: hub" wiki/*.md`, matched by title. No hub for the topic → create one (`type: hub`), link it from `_index.md`, and put the note beneath it. |

A request like "record the changes and what we learned about testing" is two rows of this table: a
work-log row for the changes, plus insight notes under the `testing` hub for the learning.

### Writing

- Every sentence states a claim. Findings as bullets: `file:line — claim. consequence.`
- Cut hedging and throat-clearing; if a claim isn't verified, say *unverified* and what would
  settle it.
- Title = the claim as a sentence. First 1–3 lines = the direct answer, so an agent can stop there.
- Dates are facts: `verifiedOn` is the day you checked the claim against code, never a guess.
- Cite `file:line`; never paste the code block.
- State what's true now, not how it was found — diagnosis narrative ("checked X, ruled out Y")
  goes in `_work-log.md`, not the note.
- No ticket IDs in the claim's prose — `tags`/`sourceCommit` already carry that; write it as a
  present-tense fact, not an event.

### Chart steps

C1. **Name the claims.** Write down each distinct claim to chart, one line each, as a sentence.
    Done when every claim is atomic (one idea) and states *what is true now*.

C2. **Find the neighbours.** For each claim, search the map:
    `ls wiki/`, `grep -il "<keyword>" wiki/*.md`, `grep -l "tags:.*<tag>" wiki/*.md`. Read every
    note that covers the same concept, code path, or ticket. Done when, for each claim, you can say
    which existing notes it *extends*, *contradicts*, or *leaves untouched*.

C3. **Redraw, then add.** In this order:
    - **Contradicted** note → rewrite its claim to what is true now (title, direct answer, body),
      and note it as "redrawn" for the report.
    - **Extended** note → fold the claim into it when it's the same idea.
    - **New idea** → a new note from `_templates/note.md`, following `AGENTS.md`.
    - Code citations: commit-pinned URLs. Take the commit from the *code* repo
      (`git -C <CODE_REPO> rev-parse HEAD`, or the commit you actually verified against), never
      the wiki repo. Write full repo paths for bare refs so `drift.py` can track them.
    Done when every claim from C1 lives in exactly one note.

C4. **Update the neighbourhood.** For every note touched in C3:
    - Add reciprocal links (A links B ⇒ B links A) in each `## Related`.
    - Re-read each neighbour's `title`/`description`; rewrite any the new claim changed.
    - Link each new note from at least one hub.
    - Bump `updatedOn` on every edited file; bump `verifiedOn` only on notes you checked against
      code this session.
    Done when no touched note states anything the new claims made false.

C5. **Log it.**
    - Ticket work → append `- YYYY-MM-DD — did X — outcome` to the question note's `## Work log`.
    - Opening, shipping, or restructuring → add a row to `wiki/_work-log.md` (newest first).
    - Any note added, extended, redrawn, or deleted in C3/C4 → one row to `wiki/_doc-changelog.md`
      (newest first), grouping everything from this pass into a single row unless the changes are
      unrelated. See `AGENTS.md`'s "Doc changelog" section for the work-log/doc-changelog split.
    - Ticket shipped → follow "When a ticket ships" in `AGENTS.md`.

C6. **Lint.** Run `<WIKI_ROOT>/scripts/lint.py`. Done when it reports 0 errors. Blank regions
    (links to notes not written yet) are fine: they mark where the map is unexplored.

C7. **Commit** in the wiki repo: `git -C <WIKI_ROOT> add <files> && git commit`. Local only unless
    the user has told you this wiki is meant to be pushed/shared.
