---
name: ingest
description: Read a document — Notion, Confluence, Jira, a PR, pasted text — record it as a source page, and file what it teaches.
disable-model-invocation: true
---

# ingest

The document: $ARGUMENTS

For the sources that aren't code: design docs, RFCs, postmortems, ticket threads, wiki pages
elsewhere. Code doesn't come through here — `/survey` handles that, and a commit is already better
provenance than anything this skill could write.

One step, no queue: fetch, record, file. **Read `AGENTS.md` in full before filing**; its "Filing"
section is canonical and is not restated here.

## Steps

1. **Dedup first.** `grep -rl "origin: <url>" agent-wiki/sources/`. Already there → say when it was
   read and what it yielded, and ask whether they want it re-read. Lint errors on two source pages
   sharing an `origin`, so this is cheaper now than later.

2. **Get the content.**
   - A URL reachable over MCP → use that connection's tools. Unregistered connection → `/add-source`
     first; it probes what actually survives conversion, which the tool schema won't tell you.
   - Pasted text → take it as given.
   - Nothing available → say so rather than half-fetching. A truncated or paywalled read that looks
     like provenance is worse than none.

3. **Refuse to launder an LLM conversation.** Invariant 7: a chat with a model can generate claims,
   not ground them. If it cited something, ingest *that*. If it cited nothing, its claims can still
   be filed — as `status: draft`, or a `question` note, with what would settle them.

4. **Read it fully.** Long document → read in chunks; don't work from the first one. Note what
   didn't survive conversion (tables, diagrams, embedded boards) rather than silently dropping it.

5. **Write the source page.** `agent-wiki/sources/<slug>.md` from `_templates/source.md`, always —
   including when the document taught you nothing. That's invariant 6, and it's what stops you
   reading the same page again in four months.
   - `outcome: filed` → `## Excerpts` with verbatim passages. **There is no local copy**, so a
     summary can't be re-derived if the upstream is edited or deleted. Quote what the claims rest
     on. Lint enforces this.
   - `outcome: nothing-new` → five lines, naming the pages that already cover it. No excerpts.
   - `outcome: superseded` → the document is out of date relative to the code. Record which claim
     is wrong and which page states what's actually true. This is a finding, not a null result, and
     it's the most useful of the three.

6. **File it** per `AGENTS.md`. Two steps carry the weight here:
   - **The contradiction pass.** A document disagreeing with the code is the most common thing this
     skill finds. The code wins; redraw the page and set the source's `outcome: superseded`.
   - **The cross-component pass.** Design docs are where contracts between components are stated
     explicitly — often the only place. Link both halves.
   Every page you create carries `sources: [../sources/<slug>.md]`.

7. **Lint** to 0 errors, **commit**, and **report** per `AGENTS.md`, redrawn pages first.

## Rules

- **Quote, don't summarize** — step 5's whole point. The excerpt is the only artifact that survives
  the upstream changing.
- **Record what you read, always.** A null result is cheap to write and expensive to rediscover.
- **File only what the wiki lacks or has wrong.** A document that told you nothing new produces a
  source page and no pages; say so rather than manufacturing content.
- If a tag you want isn't in `_tags.md`, propose it rather than coining it.
