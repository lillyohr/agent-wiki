# Filing — how to write in this wiki

Read this before you write or change any page or plan. `AGENTS.md` defines the terms
used here. `_templates/` has the shape of each page, and `_templates/examples/` has finished
examples. The top of `wiki/_log.md` shows the log format.

## Rules

1. **Write only what an agent would otherwise have to work out again.** Interesting isn't enough.
2. **Name a source on every page:** `repo`, `sources`, or `derivedFrom`. Stubs don't need one.
3. **Don't copy anything in.** Cite code by commit and documents by URL. When a source changes or
   disappears, rewrite or delete the claims that depend on it. Git keeps the old versions.
4. **A conversation with an AI is never a source.** Give its claims a real source, mark them
   `status: draft`, or turn them into stubs. The user's own decision is a source: quote the user's
   words in the page and cite `user:YYYY-MM-DD`.
5. **Rewrite pages. Don't add to the end of them.** Only `wiki/_log.md` grows at the end.
6. **Keep the wiki in its own repo**, apart from every codebase it describes. Commit locally.

## What to write, and for whom

- **Write for a new agent with no context.** This applies to pages, plans and `README.md`. That agent must find a page, judge it from its filename, and stop after the first
  few sentences. Call the user "the user", never "you". The only exception is `user-docs/`, which
  `/wiki:writeup` writes for a person.
- **Write what the code can't show.** Don't write what an agent can read faster in the code. Write
  why things are the way they are, what was tried before, where docs contradict the code, gotchas
  (traps that waste real time), what broke last time and the real fix, and what one system
  expects from another.
- **Write candidly.** The wiki is private, not a team document. Record what a shared wiki would
  leave out: what's still not understood, what gets forgotten every time, honest opinions of the
  code, and dead ends with what they ruled out.
- **Put one idea on each page, and organize pages by concept.** Never make one page per ticket,
  event, or source. When a ticket teaches something about a concept, add it to that concept's page,
  where later lessons will join it. Link pages to each other. Rewrite them as understanding grows.

## Where it goes

| What | Where |
| --- | --- |
| A claim about code, a document, or a user decision | a note, or a system page |
| A hypothesis that turned out wrong | a note, so the next agent doesn't test it again |
| A page that should exist but whose content isn't known yet | a stub (see below) |
| A plan, a feature spec, progress, or a current dead end | a file in `plans/` (see below) |
| A rule that every future change must follow | a rule note, linked from the `standards` hub |
| Why the user asked; documents that taught nothing new | `wiki/_log.md` (`Wanted:`, `Read:`) |
| The steps you took to find something | nowhere |

- **Hubs:** create a hub when a topic has two or more pages, or when the user names a topic doc. The
  template includes the `standards` hub. Link every page from a hub. Until its topic has a hub, link
  the page from `_index.md`.
- **Stubs** (`status: stub`) are placeholders. Title a stub with the concept or the open question.
  In the body, say what should be added and what would settle it. A stub needs no source,
  `volatility` or `verifiedOn`. To fill a stub, give it the claim as its title, replace the body,
  and remove `status`. If the answer needs a plan, write a plan file that links to the stub.
- **Plans:** name each plan `plans/YYYY-MM-DD-<ticket-or-slug>.md`, dated by the day the work
  started. Start it from `_templates/plan.md`. Set `status` to `open`, `shipped` or `abandoned`. A
  plan holds the steps, an optional `## Done when` with acceptance checks, a work log, optional
  `## PR review notes` (explanations for the reviewer that don't belong in the code), and links to
  the pages the work produced. Keep shipped plans. Before you close one, move everything worth
  keeping into `wiki/`.
- **Standards rules:** start each rule from `_templates/rule.md`. Link it from the hub with one line
  that says what it checks and where it applies. If a command can check the rule, put it on the
  rule's `**Check:**` line: a lint rule, grep, test or script that exits non-zero when the rule is
  broken. Put the command in the code repo. If it can't go there, put the script in a `checks/`
  folder at the wiki's root (create the folder for the first one) and call it as
  `python3 "$WIKI/checks/<name>.py"`. Only rules that no command can check are left to judgment. Rules come from three places:
  - the user's corrections during work (cite `user:YYYY-MM-DD`);
  - guides already in a code repo: link the guide from its topic hub for reference, and turn only
    the parts the user wants enforced into rule notes, each citing the guide section;
  - examples the user calls "done right" (the user approves each proposed rule).

  Keep each rule short enough to read at once: one sentence for the rule, its scope, what to do in
  each case, and one line on why. A rule that needs a long explanation is probably two rules, or
  its explanation belongs in a note on the topic hub. Never write a rule that you inferred from the
  code alone, or one that a formatter or linter already enforces.
- **Decisions made before the code exists:** when the code for a decision arrives, check the page
  against it and add `repo` and `sourceCommit`. If the code is deliberately different, rewrite the
  page.

## Procedure

`/wiki:work`, `/wiki:ingest`, `/wiki:ask` and `/wiki:audit` follow these steps. So does any agent
that writes pages outside a skill.

1. **List the claims**, one per line, in the present tense. For each claim, ask: can an agent get it
   from the cited code in two minutes? If yes, don't file it. Exception: always file gotchas and
   wrong hypotheses. They look obvious only after someone finds them.
2. **Find related pages.** Check `_index.md` and the hubs, and grep. Read every page about the same
   concept, system, or code. For each claim, note whether it adds to a page, contradicts a page,
   or touches no existing page.
3. **Look for contradictions.** Name every page that a claim makes false. Name any doc on the same
   topic that disagrees with the code. If nothing is contradicted, say so in one line.
4. **Rewrite, then add.** If a claim contradicts a page, rewrite that page's title, opening and
   body, and log it as `Rewritten:`. If a claim says the same thing as a page, add it to that page.
   Otherwise, create a new page from `_templates/`.
5. **Link the other system.** If a claim is about what one system expects from another, link
   the other system's page. If that page doesn't exist, create it as a stub. Say what breaks if
   the expectation changes.
6. **Update linked pages.** Add links in both directions under `## Related`. Read the titles and
   descriptions of the linked pages again, in case the new claim changes them. Link each new page
   from a hub, or from `_index.md` until its topic has a hub. Set `updatedOn`.
7. **Log it** with one entry in `_log.md`. If there's an open plan, add a line to its `## Work log`
   and list the pages under `## Produced`.
8. **Lint and commit.** Run `python3 scripts/lint.py` until it reports 0 errors. pre-commit blocks a
   commit that fails lint.
9. **Report** each file you changed, one bullet per file, with rewritten pages first.

For a single new claim with no related pages, do less: list the claim, check that no page covers it,
write it, link it, log it, then lint and commit.

## Page format

**Frontmatter fields:**
- `title`: the claim as a sentence. A system page uses the system's name instead.
- `description`: the question that the page answers.
- `tags`: each tag must be listed in `wiki/_tags.md`. To add a tag, propose it to the user first.
- `updatedOn`: the date of the latest edit.
- `status`: `draft` or `stub`. Remove it when the page is settled.
- `volatility`: how fast the claim can go out of date. `timeless`, `slow` (lint warns after 365
  days) or `fast` (lint warns after 90). Required on every type except hubs and stubs.
- `verifiedOn`: the last date someone checked the claim against its source: the code, the document,
  or the user. On a procedure, the last date someone ran it. Never guess this date. Leave it out
  only if `volatility` is `timeless`.
- Sources (at least one):
  - `repo`: the code's path or `org/repo`. Required when the page cites code.
  - `sourceCommit`: the commit that bare `file:line` references point to. Required when the page
    uses them.
  - `sources`: document URLs, or `user:YYYY-MM-DD` for the user's own decisions.
  - `derivedFrom`: the pages that a summary was built from.

**Writing:**
- **The title is the claim, as a sentence, not a topic:** "The config is read once at startup, so
  changes need a restart", not "Config".
- **The filename is the title in kebab-case.** If the claim is about one subsystem, start with that
  subsystem's domain tag from `wiki/_tags.md`, spelled exactly: `config-is-read-once-at-startup.md`,
  or `images-thumbnails-are-cached-by-id.md` when `images` is a domain tag. Lint rejects
  a prefix that `_tags.md` lists as a rejected spelling.
- **Answer first.** State the claim in the first 1–3 sentences, so that a reader can stop there.
- **Cite the source right after each claim it backs,** so that when a source changes, the claims
  that depend on it are easy to find. drift can check a cited claim, and `/wiki:audit` can confirm
  it in seconds. A claim about code with no citation can only be checked by investigating it
  again.
  - Code: `path/File.ext:line` inline, which is short because `repo` and `sourceCommit` are in the
    frontmatter.
  - The user's decision: `user:YYYY-MM-DD` inline.
  - A document, or code in another repo: a reference such as `[1]` or `[design doc][1]` after the
    claim, with `[1]: <url>` under a `## Sources` section just before `## Related`. Long URLs stay
    out of the sentences. List each document URL in frontmatter `sources` too. Lint checks that
    every reference is defined and listed.
- **Put one idea on each page.** If a page needs two titles, split it. If two pages make sense only
  together, merge them. If a page passes about 200 lines, check whether it holds two ideas. Hubs and
  lookup tables can be longer.
- **Make each page readable on its own.** An agent that finds the page through a search must
  understand it. Link to related ideas. Don't explain them again.
- **End with `## Related`:** `[slug](../notes/slug.md) — why to follow it`.
- **Give each procedure a `**Verify:**` line** that says what success looks like.

**Linking:**
- Link between pages with relative paths, such as `[text](../notes/slug.md)`. Don't use
  `[[wikilinks]]`.
- Make every link point to a page that exists. If a page is worth a link, it's worth creating, as a
  stub if necessary.
- Don't keep a list of backlinks in frontmatter. A list kept by hand goes out of date. Find
  backlinks with grep.
- Never link from `wiki/` to `plans/` or `user-docs/`.
- Link to code with a URL pinned to a commit:
  `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. Use a bare `path/File.ext:line`
  only when `repo` and `sourceCommit` are set, and give the file's full path in the repo.

## Style

Use bullets rather than paragraphs. Make every sentence state a claim. Don't hedge. Say what is true
now, not how you found it. If a claim isn't verified, write *unverified* and say what would settle
it.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if
> the `id` parameter happens to be undefined."
>
> Good: `auth.ts:42` — `updateUser` doesn't guard against `id` being undefined; crashes on the
> anonymous-user path.
