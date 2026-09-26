---
name: prune-wiki
description: Trim overgrown wiki notes back to atomic, generalizable claims so they stay useful to future agents, surveying _work-log.md/_doc-changelog.md for candidates.
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# prune-wiki

This wiki's notes are meant to be [evergreen](https://notes.andymatuschak.org/z5E5QawiXCMbtNtupvxeoEX):
atomic, concept-oriented, densely linked, and rewritten as understanding changes rather than
appended to (AGENTS.md, "Structure"). Notes drift from that shape over time: a finding note
accretes ticket narrative, a note grows a second unrelated claim, a code block gets pasted in
instead of cited. This skill finds and trims that bloat so notes stay short, atomic, and general
enough for an agent on a *future* ticket to use — without deleting the specific detail that makes
a claim actually useful.

`<WIKI_ROOT>/AGENTS.md` is the source of truth for note shape. Read it in full before step 3
every run; it changes.

This skill does **not** re-verify claims against code — that's `scripts/drift.py` / `/survey`'s
job. If a claim looks stale while you're in a note, say so in the final report; don't chase it
here.

## The keep/prune line

Keep a specific detail (an edge case, an exact field/flag name, a `file:line`, an error string)
when it illustrates or supports a claim a *future* ticket will plausibly hit again. Prune it when
it only made sense for the one ticket it came from and doesn't generalize.

Concretely, prune on sight:

- **Narrative/diagnosis steps** — "first checked X, ruled out Y, then found Z" — that belong in
  `_work-log.md`, not the note body. The note states what's true now, not how it was found.
- **Multi-claim notes** — a note carrying 2+ distinct ideas. Split per AGENTS.md's atomicity rule
  instead of trimming one claim into a subordinate paragraph of the other.
- **Verbatim code/output blocks** standing in for a `file:line` citation. Cite the location; don't
  paste the file.
- **A ticket ID woven into the claim's prose** ("PROJ-1621 fixed this by adding a flag"). The
  ticket is already carried by `tags` and `sourceCommit` — the claim itself should read as a
  present-tense fact, not an event. Rewrite; don't just delete the ID and leave the sentence
  narrative-shaped.
- Everything AGENTS.md's style section already flags: hedging/throat-clearing prose, and notes
  past ~200 lines that turn out to hold two ideas.

## Steps

1. **Ask the range.** MUST ask the user how far back to survey — a date, "since the last
   `prune-wiki` row in `_work-log.md`", or "last N rows." Don't default or guess; don't skip this
   even if the user's request sounds specific enough to imply a range. Done when you have a
   concrete cutoff.

2. **Survey candidates.** Read `wiki/_doc-changelog.md` and `wiki/_work-log.md` back to the
   cutoff. Collect every note referenced in their `Note(s)`/`Notes` cells and read each one.

3. **Screen each candidate** against [The keep/prune line](#the-keepprune-line). For each note,
   decide: clean (no action), trim (cut bloat, keep the claim), or split (extract a second atomic
   note). Done when every candidate has a verdict.

4. **Follow links while in scope.** A note linked from a candidate, or living in the same hub, is
   fair game to trim in this same pass if it has the same bloat pattern — even if its own
   `_doc-changelog.md`/`_work-log.md` row falls outside the cutoff. Only follow links from notes
   you already opened; don't sweep a whole hub speculatively.

5. **Prune.**
   - Trim: cut the narrative/bloat, keep the atomic claim(s) intact, replace pasted code with
     `file:line` citations, rewrite ticket-ID-in-prose as a present-tense fact.
   - Split: pull the second claim into a new note from `_templates/note.md`, link it both ways in
     `## Related`, and link it from a hub per AGENTS.md.
   - Re-read `## Related` on every trimmed/split note — a link justified by the cut prose may now
     be dead weight; a link the split note needs may now be missing.
   - Bump `updatedOn` on every file touched. Do not bump `verifiedOn` — pruning isn't reverifying
     against code.

6. **Lint.** Run `<WIKI_ROOT>/scripts/lint.py`. Done when it reports 0 errors.

7. **Log it.**
   - `wiki/_doc-changelog.md`: one row, `Note(s)` grouped by `Redrawn:` (trimmed) / `New:` (split
     off) / `Deleted:` (if a note was fully subsumed), `Why` = what kind of bloat was cut.
   - `wiki/_work-log.md`: one row, topic `prune-wiki`, tags for the domain touched, `Notes` linking
     every file changed. This row is what the next `prune-wiki` run treats as "since last pass" if
     the user picks that option in step 1.

8. **Commit** in the wiki repo, local only unless the user has told you this wiki is meant to be
   pushed/shared: `git -C <WIKI_ROOT> add <files> && git commit`.

9. **Report** every file changed, one bullet each: `` `note.md` — what was cut/split and why ``.
   Note anything you noticed but left alone because it's a correctness question, not a bloat
   question (point to `/survey` or `drift.py` for that).
