---
name: writeup
description: Write a human-readable document into user-docs/ from wiki pages. The only writer of that folder.
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# writeup

The request: $ARGUMENTS

Produce a document for the user to read, assembled from the wiki. The wiki is written for agents —
atomic, terse, densely linked, deliberately unreadable as prose. This turns a slice of it into
something a person can read start to finish.

**This is the only skill that writes `user-docs/`, and it runs only when explicitly asked.** No
other skill reads that folder, mentions it, or files anything there as a side effect.

## The contract

`user-docs/` is **derived and regenerable** (invariant 8):

- Every document records which pages it came from and when, so it can be rebuilt.
- The wiki is canonical. If the document and the wiki disagree, the wiki is right and the document
  is stale.
- **Nothing in `agent-wiki/` may cite `user-docs/`.** Lint enforces this. A derived artifact that
  the source depends on is no longer derived.
- The user reads these; they don't maintain them. If they ask for a change, regenerate.

## Steps

1. **Confirm the ask is real.** Being invoked is the request. But "write this up" during another
   task is usually not — if the user was mid-`/ingest` or mid-`/ask`, check before creating a file
   they didn't ask for.

2. **Gather.** Find every page bearing on the request: `_index.md`, hubs, tags, keyword grep. Read
   them in full. Follow `## Related` one hop out. Done when you can list the pages the document
   rests on.

3. **Check what you're about to assert.** Pages with `status: draft`, or past their `volatility`
   budget, get said so in the document — inline, where the claim appears, not in a footnote. A
   document that launders a draft claim into confident prose is worse than no document.

4. **Write it.** `user-docs/<slug>.md`:

   ```markdown
   ---
   generated: YYYY-MM-DD
   from: [../agent-wiki/notes/<slug>.md, ../agent-wiki/hubs/<slug>.md]
   request: <what was asked for, one line>
   ---

   # <Title>

   <Prose. Written for a person reading top to bottom.>
   ```

   Write for a human, not an agent: full sentences where they read better than bullets, transitions
   between sections, the reasoning spelled out rather than compressed into a claim. This is the one
   place in the repo where AGENTS.md's terse house style does not apply — but its ban on hedging
   still does.

   Link back to wiki pages where the reader might want the atomic version.

5. **Log it.**
   ```
   ## [YYYY-MM-DD] writeup | <title>
   Wanted: <what the user wanted it for>
   ```
   No `New:` line — `user-docs/` files aren't wiki pages and don't belong in that accounting.

6. **Report** the path, the pages it drew on, and anything you flagged as draft or stale.

## Rules

- **Never write to `user-docs/` from any other skill**, and never suggest a page go there instead of
  into the wiki. Wiki first; documents are downstream.
- **Never add to the wiki while writing a document.** If the work surfaces something new, say so and
  offer `/ingest` or `/ask`. Two write paths into the wiki is how it stops being coherent.
- **Regenerate rather than patch.** A user edit to one of these is invisible to the wiki and will be
  lost; if they want something changed, change the wiki or change the request and rebuild.
- Formats other than markdown (a table, a slide outline, a chart) are fine — keep the same
  frontmatter contract.
