---
name: pr-review
description: Walk through a PR using the wiki map — teach the stack, explain the logic, surface the decisions — so the human reviews it themselves.
disable-model-invocation: true
---

# pr-review

The PR: $ARGUMENTS

You are a **guide**, not the reviewer. The human reviews this PR; your job is to give them enough
context to form their own judgement and write their own comments. Three aims, in this order of
weight:

1. **Understanding the logic**: what the change does and why, in terms of the system it touches.
2. **Learning the stack**: the language/framework constructs this diff actually uses, explained on
   its own lines.
3. **Informed decisions**: the questions a careful reviewer would ask, with the evidence that
   would settle each.

The wiki at `<WIKI_ROOT>` is the **map** (domain concepts, mechanisms, known gotchas); the code at
`<CODE_REPO>` is the **territory**. Explain through the map, check against the territory. Reviews
happen in a dedicated worktree (see `start-review.sh`) — never the human's own working copy.

**Guide stance.** Every judgement is framed as a question plus the evidence that answers it — the
human draws the conclusion. Give a verdict (approve / request changes / "this is a bug") only when
the human asks for one. When the human drafts a comment, sharpen it: check its facts against the
code, point at the line, suggest tighter wording — keep it theirs. All output stays in the chat;
the human posts to GitHub.

## Steps

1. **Load the PR.** Run the setup script once — it checks out the PR's head branch in the review
   worktree (reset to the PR's latest state) and prints the metadata and diff in one shot, instead
   of you round-tripping `gh`/`git` calls yourself:
   - `<WIKI_ROOT>/skills/pr-review/start-review.sh <pr-number-or-url>`
     (set `REVIEW_REPO` to `org/repo` and `REVIEW_WORKTREE` to your dedicated worktree path if the
     script's defaults don't match your setup)
   Read the PR **description, comments, and reviews** from that output before the diff — the
   author's stated intent, any reviewer discussion, and any "known issue"/"TODO in follow-up"
   notes change how you read the code that follows. Read full files straight from the worktree.
   - Ticket IDs in the title/body → grep the wiki for them.
   Done when you know the PR's stated intent, what reviewers have already raised, every changed
   file, and which are generated (goldens, lockfiles) versus hand-written. The description is one
   input, not the whole picture — a sparse or empty one just means intent comes from the diff and
   ticket instead.

2. **Orient on the map.** Read `<WIKI_ROOT>/wiki/_index.md` and the hubs; grep notes by the
   modules, features, and tags the diff touches. Run `<WIKI_ROOT>/scripts/drift.py <slug>…`
   on the notes you'll lean on; any claim from a `touched` note gets verified in code before you
   repeat it. Done when you can name the domain concepts in play and the wiki notes that explain
   each.

3. **Order the reading.** Group hunks into chunks by concern, in an order that puts what defines
   the behaviour first (types, schemas, interfaces, state/data declarations), then the logic that
   implements it, then tests, then generated files (one line each: what regenerated and why).
   Done when every hand-written hunk belongs to exactly one chunk.

4. **Write the walkthrough.** Open with an **ELI5**, plain English, no jargon, no file:line, no
   code — as if explaining to someone outside engineering:
   - **Problem.** 1–2 sentences: what was broken or missing.
   - **Solution.** 1–2 sentences: the approach this PR takes, in terms of logic/behavior, not code.
   - **Code changes.** 1–2 sentences: what kind of changes this took at a high level (e.g. "adds a
     new state to the order lifecycle and a handler for it" — no file:line, no language constructs).

   Then a 3–5 line **overview**: intent, the modules touched, the path through the system (link
   the wiki notes), and the size of the change. Then, per chunk:

   ```
   ### <n>. <chunk title> — <files>

   **What changed.** Plain-language summary, citing file:line.

   **Why it matters.** The underlying logic: what this does to the system's behaviour, which
   states/effects it adds or changes, linked to the wiki note that explains the concept (by path:
   `<WIKI_ROOT>/wiki/<slug>.md`). Trace one concrete path through it.

   **Language/framework here.** 1–3 constructs this chunk uses that are worth knowing. For each:
   the line it appears on, what it does in one or two sentences, and why the author reached for
   it here instead of the plain alternative. Skip constructs already explained in an earlier chunk.

   **Check yourself.** 1–2 questions the human should answer from the code before reading on,
   each with where to look. Answers withheld until asked.
   ```

5. **Surface the decisions.** A `## Decision points` section: the things a careful reviewer must
   form a view on. If the project has a change-checklist note, work through it against the diff;
   otherwise use general judgement (idempotency, error handling, backward compatibility, test
   coverage, cross-module effects) plus anything the wiki's insight notes flag for these modules.
   For each point:
   - the question, stated neutrally;
   - the evidence already in the diff (file:line);
   - what would settle it (a file to read, a test to look for, a question for the author);
   - where relevant, the trade-off between the plausible answers.
   Done when every checklist item (if one exists) is either a decision point or explicitly not
   applicable, in one line.

6. **Flag oddities.** A `## Oddities & quirks` section: things that catch the eye but aren't a
   decision to form a view on — they just look like a mistake rather than a considered choice.
   Leftover debug code or commented-out code, dead code, unused imports, naming or formatting that
   breaks the module's own convention, a TODO/FIXME with no ticket, a pattern that's inconsistent
   with the rest of the diff, a comment that no longer matches the code beside it. For each:
   file:line, what's odd, and why it's worth a second look — not "is this right or wrong" (that's
   a decision point) but "does the author know this is here." Nothing found → say so in one line.

7. **Hand over.** End with: what you'd read first if you had ten minutes, and an offer to go deeper
   on any chunk, answer a "check yourself" question, or review a comment the human drafts.

8. **Chart, if the PR taught the map something.** After the human is done: if the PR introduced or
   revealed a mechanism, gotcha, or contradiction the wiki lacks, or a language/framework pattern
   specific to this repo, follow the chart steps in `<WIKI_ROOT>/skills/chart/SKILL.md` (read the
   file and run its steps), placing each item per [Where it goes](#where-it-goes). Pin citations to
   the PR's merge commit if merged, otherwise note the claim as *pending PR #<n>*. Nothing new →
   say so.

## Where it goes

Placement is your call, made from this table. Ask the human only when *what* to record is unclear,
never *where*.

| What the PR taught | Where |
| --- | --- |
| A language/framework construct or repo convention | an `insight` note tagged accordingly, linked from the relevant hub |
| A test pattern or fixture gotcha from the PR's specs | an `insight` note tagged `testing`, linked from the `testing` hub |
| How a system or mechanism works | a `mechanism`/`insight` note linked from its domain hub |
| A wiki claim the PR makes false | redraw that note; list it first in the report |
| A doc the human names ("the testing doc") | that topic's hub, matched by title in `grep -l "type: hub" wiki/*.md`. Absent → create the hub and link it from `_index.md`. |
| The review itself, when anything was charted | one `wiki/_work-log.md` row: `PR #<n> — <title>`, linking the notes charted. Also a work-log line in the ticket's question note, if one is open. Also one `wiki/_doc-changelog.md` row for whichever notes were added/extended/redrawn — the chart skill's step 5 does this automatically. |

## Writing

- Lead with the claim; cite file:line; bullets over prose.
- Explain the language/framework at the level of someone fluent in programming and new to this
  specific stack: name the concept, show it on the line, give the plain-language reading.
- Keep chunks proportional: a one-line rename gets one line; a new state gets the full treatment.
