---
name: prune
description: Trim wiki pages back to atomic claims and sweep the source pages, so the wiki stays useful as it grows.
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# prune

Pages drift out of shape over time: a note accretes narrative, grows a second unrelated claim, or
gets a code block pasted in where a citation belonged. Source pages accumulate duplicates and
reads that have gone stale. This trims both.

Wikis are abandoned because maintenance cost grows faster than value. This skill is where that cost
gets paid down.

`AGENTS.md` is the source of truth for page shape. **Read it in full before step 4 every run.**

This skill does **not** re-verify claims against the world — that's `/audit`. If a claim looks
wrong while you're in a page, note it in the report and move on.

## The keep/prune line

Keep a specific detail — an edge case, an exact name, a `file:line`, an error string — when it
supports a claim that will plausibly come up again. Prune it when it only made sense for the one
occasion it came from.

Prune on sight:

- **Narrative and diagnosis.** "First checked X, ruled out Y, then found Z." That belongs in
  `_log.md`. The page states what is true now.
  *Exception:* a ruled-out hypothesis is a durable claim — "the retry path was not the cause"
  saves re-testing. Keep the falsification; cut the story around it.
- **Multi-claim pages.** Two distinct ideas in one page. Split them per AGENTS.md's atomicity rule;
  don't demote one to a subordinate paragraph.
- **Pasted code or output** standing in for a citation. Cite the location.
- **A ticket woven into the prose** — "PROJ-1621 fixed this by adding a flag". `tags` and the log
  already carry that; rewrite the claim as a present-tense fact, not an event.
- Everything AGENTS.md's style section flags: hedging, throat-clearing, and pages past ~200 lines
  that turn out to hold two ideas.

## Steps

1. **Ask the range. Always.** A date, "since the last prune entry in `_log.md`", or "the last N
   entries". Don't default, don't guess, and don't skip this because the request sounded specific.
   Done when you have a concrete cutoff.

2. **Survey candidates.** Read `_log.md` back to the cutoff. Collect every page named in its
   `New:`/`Extended:`/`Redrawn:` lines and read each.

3. **Screen each** against the keep/prune line: *clean* (no action), *trim* (cut bloat, keep the
   claim), or *split* (extract a second atomic page). Done when every candidate has a verdict.

4. **Follow links while in scope.** A page linked from a candidate, or sharing its hub, is fair game
   in this pass if it shows the same bloat — even if its own log entry predates the cutoff. Only
   follow from pages you already opened; don't sweep a hub speculatively.

5. **Prune the pages.**
   - Trim: cut the bloat, keep the claims intact, replace pasted code with citations.
   - Split: pull the second claim into a new page from `_templates/`, link both ways, link from a
     hub.
   - Re-read `## Related` on everything touched — a link justified by cut prose is now dead weight;
     a split page may need links the original didn't.
   - Bump `updatedOn`. **Never bump `verifiedOn`** — pruning is not re-verifying.

6. **Sweep the source pages.** There is no raw queue here — `sources/` is both the provenance layer
   and the record of what's been read, so it needs its own pass:
   - **Never delete a source page a note cites.** It's that claim's only remaining account of what
     the upstream said, and there is no local copy behind it. Check first:
     `grep -rl "sources:.*<slug>" agent-wiki/`.
   - **`outcome: nothing-new` pages stay, however thin.** Five lines saying "already covered" is
     the entire point of writing them — deleting one means reading that document again in four
     months. This is the most likely thing to prune by mistake.
   - **Merge duplicate origins.** Two pages with the same `origin` (lint errors on this): keep the
     later `fetchedOn`, fold in anything the earlier one recorded that the later one lost.
   - **Flag, don't fix, stale reads.** A page past its 180-day `fetchedOn` budget needs the document
     re-read, which is `/ingest`'s job, not this one. List them in the report.

7. **Lint.** `scripts/lint.py` to 0 errors.

8. **Log it.** One `_log.md` entry:
   ```
   ## [YYYY-MM-DD] prune | <range covered>
   Wanted: <why now>
   Redrawn: <trimmed pages> — <what kind of bloat>
   New: <pages split off>
   Deleted: <pages> — <why>
   ```
   This entry is what the next run treats as "since the last prune".

9. **Commit.**

10. **Report** every file changed, one bullet each. Separately list anything you left alone because
    it's a correctness question rather than a shape question, and point at `/audit` for it.
