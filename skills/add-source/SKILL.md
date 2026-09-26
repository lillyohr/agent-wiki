---
name: add-source
description: Register a new MCP connection or source kind (Notion, Confluence, Jira, a docs folder) with the wiki — probe it, map it to the schema, and wire it into /ingest and /ingest.
disable-model-invocation: true
---

# add-source

The source kind: $ARGUMENTS

Teach the wiki about a new place sources come from. Run this **once per connection**, not once per
document — after that, `/ingest` and `/ingest` know how to handle it.

This is the one skill that proposes edits to `AGENTS.md`. That file is the schema and the user owns
it (invariant 1), so every change here is **proposed as a diff and approved before it lands** —
never written silently. Karpathy's framing is that the human and the agent co-evolve the schema
together; this is where that happens.

`allowed-tools` is deliberately unset: this skill has to call whatever MCP tools the new connection
exposes, which aren't knowable in advance.

## Why this exists

A connection wired up carelessly produces sources that can't be deduplicated, can't be re-found,
and can't be told apart six months later. The three failures, all of which look fine on day one:

- **No stable identifier.** Filing by title or URL means a renamed page becomes a second source and
  nothing notices.
- **Inconsistent transport tokens.** `notion`, `mcp-notion`, `Notion` across three sessions, and
  grep stops working — the same failure `_tags.md` exists to prevent.
- **Untested conversion.** Writing down how a connection works without reading a real document
  through it. Tables, diagrams, attachments, and long pages are where it breaks, and you find out
  during a real ingest instead.

## Steps

1. **Find out what's actually connected.** List the MCP tools available for this server and read
   their schemas. Do not assume a capability from the product name — a Notion connection may be
   read-only, may not reach databases, may not resolve comments. Done when you can name which tools
   read content, which search, and which do neither.
   Nothing available → say so and stop. The user may need to authorize the connection first.

2. **Probe with one real document.** Ask the user for a representative one — ideally the messiest
   they can think of — and read it end to end. Record what you find:
   - How does the content arrive? Markdown, HTML, blocks, plain text?
   - What survives conversion, and what doesn't: tables, code blocks, diagrams, embedded
     Figma/Miro, images, footnotes, comments, inline mentions?
   - Is it paginated or truncated? What's the size limit before it is?
   - Are there attachments, and can they be fetched separately?

   **Do not skip this and write from the tool schema.** The point of this skill is that the schema
   tells you what the API offers, not what the content looks like when it arrives.

3. **Find the stable identifier.** The crux. `origin:` must survive renames and moves, because it
   is what dedup greps on. Notion has a page UUID; Confluence a `pageId`; Jira an issue key; GitHub
   an owner/repo/number. Titles change and URLs redirect — neither is an identifier.
   Done when you can state the canonical form, and have verified it resolves back to the document.
   No stable identifier exists → say so; that connection will accumulate duplicates and the user
   should know before relying on it.

4. **Pick the transport token.** A single lowercase value used forever after: `mcp:notion`,
   `mcp:confluence`, `mcp:jira`, `paste`, `web`, `local`. Check what's already in use
   (`grep -rho "^via: .*" agent-wiki/sources/ | sort -u`) and match the existing convention rather
   than coining a variant.

5. **Map it to the schema.** Which of this source's objects become what:
   - A document → a `source` page. Always.
   - A thing the docs are *about* — a service, a team, a product, a person → an `component` page.
   - A space, project, or database → usually a `hub`, sometimes a tag.
   - A ticket or issue → a `question` note if it's an open investigation; otherwise just a source.

   Propose new `_tags.md` entries if this connection introduces a vocabulary the wiki lacks. Don't
   register tags speculatively — only ones the probe document actually needed.

6. **Name the failure modes** you hit or expect: permission errors on private pages, rate limits,
   content that silently doesn't convert, documents too long for one read. Each needs a one-line
   instruction for what `/ingest` should do about it. "Fails silently" is the dangerous one — say how
   to detect it.

7. **Propose the schema edit.** Show the user a diff, in this order, and get approval before
   writing:
   - `AGENTS.md` — the connection listed among source kinds, with its `origin:` form, its transport
     token, and its handling notes.
   - `skills/ingest/SKILL.md` — this connection named in its "get the content" step, so a future
     run reaches for the right tool instead of improvising.
   - `agent-wiki/_tags.md` — any new tags from step 5.

   Keep each addition to a few lines. The schema is read in full on every ingest; a paragraph per
   connection is affordable, a page per connection is not.

8. **Test end to end.** Actually run `/ingest` on the probe document from step 2, then `/ingest` it.
   Then `scripts/lint.py`. Done when a real source page exists and lint reports 0 errors. A
   connection that hasn't survived one full round trip is not registered, whatever the docs say.

9. **Log it.**
   ```
   ## [YYYY-MM-DD] add-source | <connection>
   Wanted: <what the user wants to pull from it>
   New: <the probe document's source page, plus any entity/hub pages>
   ```

10. **Report:** the transport token, the `origin:` form, what doesn't convert, and the files
    changed. State the limitations plainly — they're the part that matters later.

## Rules

- **Probe before you document.** Step 2 is the skill; everything else is bookkeeping.
- **Never edit `AGENTS.md` without showing the diff first.** The user owns the schema.
- **One token per connection, forever.** Changing it later orphans every source already filed
  under the old one.
- **Don't register a connection you couldn't round-trip.** A half-working integration described as
  working is worse than none.
- If the source is something the user can only paste (no API, no MCP), that's a valid outcome:
  register it as `via: paste` with a note on what to paste and what gets lost.
