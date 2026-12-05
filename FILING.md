# Filing — how to write in this wiki

Read this before writing or changing any page, plan, or `ABOUT.md`. In this file, **the wiki** is
this whole repo, **pages** are the files in `wiki/`, and **notes** are the pages in `wiki/notes/`.
Page shapes are in `_templates/`, with finished examples in `_templates/examples/`. The log format is
at the top of `wiki/_log.md`.

## Rules

1. **Write only what an agent would otherwise have to work out again.** Interesting isn't enough.
2. **Every page names its source:** `repo`, `sources`, or `derivedFrom`. Stubs are the exception.
3. **Nothing is copied in.** Cite code by commit and documents by URL. When a source changes or
   disappears, rewrite or delete the claims that rested on it; git keeps what they said.
4. **A conversation with an AI is never a source.** Give its claims a real source, mark them
   `status: draft`, or turn them into stubs. The user's own decision is a source: quote their words
   in the page and cite `user:YYYY-MM-DD`.
5. **Rewrite pages; don't append to them.** `wiki/_log.md` is the only file you add to at the end.
6. **The wiki is its own repo**, separate from every codebase it describes. Commit locally.

## What to write, and for whom

- **For a new agent with no context.** Everything here — pages, plans, `ABOUT.md`, `README.md` —
  is written so that agent can find a page, judge it from its filename, and stop after the first
  few sentences. Call the user "the user", never "you". The one exception is `user-docs/`, written
  for a person by `/wiki:writeup`.
- **What the code can't tell you.** If reading the code is faster, don't write it. Write why things
  are the way they are, what was tried before, where docs contradict the code, gotchas that cost a
  day, what broke last time and the real fix, and what one component expects from another.
- **Candidly.** The wiki is private, not a team document. Record what a shared wiki would leave
  out: what's still not understood, what gets forgotten every time, honest assessments of code,
  dead ends and what they ruled out.
- **One idea per page, organized by concept.** Never one page per ticket, event, or source. What a
  ticket teaches about a concept goes on that concept's page, where later lessons will join it.
  Link pages to each other, and rewrite them as understanding grows.

## Where it goes

| What | Where |
| --- | --- |
| A claim about code, a document, or a user decision | a note, or a component page |
| A hypothesis that turned out wrong | a note: it saves the next agent from testing it again |
| A page that should exist but whose content isn't known yet | a stub (below) |
| A plan, a feature spec, progress, dead ends in progress | a file in `plans/` (below) |
| A rule every future change must follow | a rule note, linked from the `standards` hub (below) |
| Why the user asked; documents that taught nothing new | `wiki/_log.md` (`Wanted:`, `Read:`) |
| How you got there, step by step | nowhere |

- **Hubs** are created when a topic has two or more pages, or when the user names a topic doc. The
  `standards` hub ships with the template. Every page is linked from a hub, or from `_index.md`
  until its topic has a hub.
- **Stubs** (`status: stub`) are placeholders. Title one by the concept or open question, and say in
  the body what should be added and what would settle it. A stub needs no source, `volatility` or
  `verifiedOn`. To fill one, retitle it to the claim, replace the body, and remove `status`. If
  answering the question takes a plan, write a plan file that links to the stub.
- **Plans** are named `plans/YYYY-MM-DD-<ticket-or-slug>.md`, dated by when the work started, and
  made from `_templates/plan.md`. `status` is `open`, `shipped` or `abandoned`. A plan holds the
  steps, an optional `## Done when` (acceptance criteria written as checks), a work log, and links
  to the pages the work produced. Keep shipped plans, but make sure everything worth keeping from
  them is already in `wiki/`.
- **Standards rules** are notes made from `_templates/rule.md`, each linked from the hub with one
  line on what it checks and where it applies. Rules come from three places: the user's
  corrections during work (cite `user:YYYY-MM-DD`), guides already in a code repo (link them by
  URL; don't restate them), and examples the user calls "done right" (the user approves each
  proposed rule). Never write a rule inferred from the code alone, or one a formatter or linter
  already enforces.
- **Decisions made before code exists:** when the code implementing a decision lands, check the
  page against it and add `repo` and `sourceCommit`. If the code deliberately differs, rewrite the
  page.

## Procedure

`/wiki:work`, `/wiki:ingest`, `/wiki:ask` and `/wiki:audit` follow these steps, and so does any agent
writing pages outside a skill.

1. **List the claims**, one line each, in the present tense. For each one, ask: could an agent get
   this by reading the cited code in a minute or two? If so, don't write it down. Gotchas and
   wrong hypotheses are the exception: they only look obvious once you know them.
2. **Find related pages.** Check `_index.md`, the hubs, and grep. Read every page on the same
   concept, component, or code path. For each claim, note whether it extends a page, contradicts
   one, or touches nothing existing.
3. **Look for contradictions.** Name every page a claim makes false, and any doc on the same topic
   that disagrees with the code. If nothing is contradicted, say so in one line.
4. **Rewrite, then add.** If a page is contradicted, rewrite its title, opening and body, and log it
   as `Rewritten:`. If a claim says the same thing as an existing page, add it to that page.
   Otherwise, create a new page from `_templates/`.
5. **Link the other side.** If a claim is about what one component expects from another, link the
   other component's page, creating it as a stub if it doesn't exist. Say what breaks if the
   expectation changes.
6. **Update linked pages.** Add links in both directions under `## Related`. Re-read the titles and
   descriptions of the pages you linked, in case the new claim changes them. Link new pages from a
   hub, or from `_index.md` until the topic has one. Set `updatedOn`.
7. **Log it** with one entry in `_log.md`. If there's an open plan, add a line to its `## Work log`
   and list the pages under `## Produced`.
8. **Lint and commit.** Run `python3 scripts/lint.py` until it reports 0 errors. pre-commit blocks a
   commit that fails lint.
9. **Report** every file you changed, one bullet each, rewritten pages first.

For a single new claim with no related pages, the short version is: list it, check nothing already
covers it, write it, link it, log it, then lint and commit.

## Page format

**Frontmatter fields:**
- `title` — the claim as a sentence. Components are named instead.
- `description` — the question the page answers.
- `tags` — each one listed in `wiki/_tags.md`. Propose a new tag to the user instead of adding it.
- `updatedOn` — the date of the latest edit.
- `status` — `draft` or `stub`. Leave it out once the page is settled.
- `volatility` — how fast the claim can go stale: `timeless`, `slow` (lint warns after 365 days) or
  `fast` (after 90). Required on every type except hubs and stubs.
- `verifiedOn` — the last date the claim was checked against its source: the code, the document,
  or the user. On a procedure, the last date it was run. Never guess it. Leave it out only if
  `volatility` is `timeless`.
- Sources, at least one:
  - `repo` — the code's path or `org/repo`. Required when the page cites code.
  - `sourceCommit` — the commit that bare `file:line` references point at. Required when the page
    uses them.
  - `sources` — document URLs, or `user:YYYY-MM-DD` for the user's own decisions.
  - `derivedFrom` — the pages a summary was built from.

**Writing:**
- **The title is the claim, as a sentence, not a topic:** "The config is read once at startup, so
  changes need a restart", not "Config".
- **The filename** is the title in kebab-case, starting with the subsystem's name when the claim is
  about one subsystem: `config-is-read-once-at-startup.md`.
- **Answer first.** The first 1–3 sentences state the claim, so a reader can stop there.
- **One idea per page.** If a page needs two titles, split it. If two pages only make sense
  together, merge them. Past about 200 lines, check whether it holds two ideas. Hubs and lookup
  tables can be longer.
- **Readable on its own.** An agent who lands on the page from a search must understand it. Link to
  related ideas instead of explaining them again.
- **End with `## Related`:** `[slug](../notes/slug.md) — why to follow it`.
- **A procedure** has a `**Verify:**` line saying what success looks like.

**Linking:**
- Link between pages with relative paths, like `[text](../notes/slug.md)`. No `[[wikilinks]]`.
- Every link must point to a page that exists. If a page is worth linking, it's worth creating, as
  a stub if necessary.
- Don't keep a list of backlinks in frontmatter; a hand-kept list goes out of date. Find backlinks
  with grep.
- Pages in `wiki/` never link to `plans/` or `user-docs/`.
- Link to code with a URL pinned to a commit:
  `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. A bare `path/File.ext:line` is
  allowed only when `repo` and `sourceCommit` are set, and must use the file's full path in the
  repo.

## Style

Use bullets rather than paragraphs. Every sentence states a claim. Don't hedge. Say what is true
now, not how you found it out. If a claim isn't verified, say *unverified* and what would settle it.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if
> the `id` parameter happens to be undefined."
>
> Good: `auth.ts:42` — `updateUser` doesn't guard against `id` being undefined; crashes on the
> anonymous-user path.
