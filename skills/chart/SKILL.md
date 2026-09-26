---
name: chart
description: Chart what was just learned onto the wiki map at <WIKI_ROOT>.
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Bash, Grep, Glob
---

# chart

The wiki at `<WIKI_ROOT>` is the **map**; the code (`<CODE_REPO>`) is the **territory**. Charting
puts territory knowledge onto the map so the next agent starts ahead.

Charting is **capture**, not summary: chart only what the map lacks or has wrong: a non-obvious
claim, a gotcha, a corrected fact, a mechanism. If the session produced nothing like that, say so
and stop.

`<WIKI_ROOT>/AGENTS.md` is the source of truth for note shape (types, frontmatter, titles, links,
tags). Read it in full before step 3 every run; it changes.

Placement is your call, made from the table below. Ask the user only when *what* to record is
unclear, never *where*.

## Where it goes

| What you're recording | Where |
| --- | --- |
| **What was done**: changes made, work finished | one row in `wiki/_work-log.md`. Ticket work also gets a line in the ticket's question note `## Work log`. |
| **Which notes changed and how**: new/extended/redrawn/deleted | one row in `wiki/_doc-changelog.md` |
| **What is now true or was learned**: a mechanism, gotcha, test pattern, convention | an atomic note (usually `insight`), linked from its topic's hub |
| **A doc the user names** ("the testing doc", "the deploy notes") | that topic's hub: `grep -l "type: hub" wiki/*.md`, matched by title. No hub for the topic → create one (`type: hub`), link it from `_index.md`, and put the note beneath it. |

A request like "record the changes and what we learned about testing" is two rows of this table: a
work-log row for the changes, plus insight notes under the `testing` hub for the learning.

## Writing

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

## Steps

1. **Name the claims.** Write down each distinct claim to chart, one line each, as a sentence.
   Done when every claim is atomic (one idea) and states *what is true now*.

2. **Find the neighbours.** For each claim, search the map:
   `ls wiki/`, `grep -il "<keyword>" wiki/*.md`, `grep -l "tags:.*<tag>" wiki/*.md`. Read every
   note that covers the same concept, code path, or ticket. Done when, for each claim, you can say
   which existing notes it *extends*, *contradicts*, or *leaves untouched*.

3. **Redraw, then add.** In this order:
   - **Contradicted** note → rewrite its claim to what is true now (title, direct answer, body),
     and list it under "redrawn" in the report so the human sees every contradiction.
   - **Extended** note → fold the claim into it when it's the same idea.
   - **New idea** → a new note from `_templates/note.md`, following `AGENTS.md`.
   - Code citations: commit-pinned URLs. Take the commit from the *code* repo
     (`git -C <CODE_REPO> rev-parse HEAD`, or the commit you actually verified against), never the
     wiki repo. Write full repo paths for bare refs so `scripts/drift.py` can track them.
   Done when every claim from step 1 lives in exactly one note.

4. **Update the neighbourhood.** For every note touched in step 3:
   - Add reciprocal links (A links B ⇒ B links A) in each `## Related`.
   - Re-read each neighbour's `title`/`description`; rewrite any the new claim changed.
   - Link each new note from at least one hub.
   - Bump `updatedOn` on every edited file; bump `verifiedOn` only on notes you checked against
     code this session.
   Done when no touched note states anything the new claims made false.

5. **Log it.**
   - Ticket work with an open `type: question` note → append
     `- YYYY-MM-DD — did X — outcome` to its `## Work log`.
   - Opening, shipping, or restructuring → add a row to `wiki/_work-log.md` (newest first).
   - Any note added, extended, redrawn, or deleted in step 3/4 → one row to
     `wiki/_doc-changelog.md` (newest first), grouping this pass's changes into a single row unless
     the changes are unrelated. See `AGENTS.md`'s "Doc changelog" section for the split from the
     work log.
   - Ticket shipped → follow "When a ticket ships" in `AGENTS.md`.

6. **Lint.** Run `<WIKI_ROOT>/scripts/lint.py`. Done when it reports 0 errors. Blank regions
   (links to notes not written yet) are fine: they mark where the map is unexplored.

7. **Commit** in the wiki repo: `git -C <WIKI_ROOT> add <files> && git commit`. Local only unless
   the user has told you this wiki is meant to be pushed/shared.

8. **Report** every file changed, one bullet each: `` `note.md` — what changed; why it went
   there ``. List redrawn notes (contradictions) first.
