---
name: writeup
description: Turn a slice of the wiki into a document for a person to read start to finish, in user-docs/. Use when the user wants to understand an area, onboard someone, or share an explanation. The only skill that writes user-docs/.
disable-model-invocation: true
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, AskUserQuestion
---

# writeup

The request: $ARGUMENTS

The wiki is terse and atomic for agents. This assembles part of it into prose a person can follow.
Documents are derived: the wiki is canonical, and a stale document is regenerated, never patched.

## Steps

1. **Gather.** `_index.md`, hubs, tags, grep; read the pages in full and follow `## Related` one
   hop. Done when you can list the pages the document rests on.

2. **Check what you'll assert.** Draft, stub, or past-budget claims are flagged inline where they
   appear. Don't turn a draft into confident prose.

3. **Write** `user-docs/<slug>.md`:

   ```markdown
   ---
   generated: YYYY-MM-DD
   from: [../wiki/notes/<slug>.md, ../wiki/hubs/<slug>.md]
   request: <what was asked for, one line>
   ---
   ```

   Write for the reader described in `ABOUT.md` (or the audience the user names): full sentences,
   transitions, reasoning spelled out. The terse house style doesn't apply here; the ban on hedging
   does. Link back to wiki pages for the atomic version.

4. **Log** `## [date] writeup | <title>` with a `Wanted:` line (no `New:`; these aren't wiki pages).
   Report the path, the pages it drew on, and anything flagged as draft or stale.

## Rules

- Never add to the wiki while writing; if something new surfaces, say so and offer `/wiki:work` or
  `/wiki:ingest`.
- A requested change → change the wiki or the request, then regenerate.
