# Filing — how to write in this wiki

Read this before writing or changing any page, plan, or `ABOUT.md`. Page shapes are in
`_templates/` (with finished examples in `_templates/examples/`); the log format is in the header of
`wiki/_log.md`.

## Rules

1. **Only what's load-bearing.** File what an agent would otherwise have to re-derive. Interesting
   is not the bar.
2. **Every page has provenance:** a non-empty `repo`, `sources`, or `derivedFrom` (stubs excepted).
3. **Nothing is copied in.** Code is cited by commit, documents by URL. When a source changes or
   disappears, the claims resting on it are rewritten or deleted; git holds what they said.
4. **An LLM conversation is never a source.** Its claims get real provenance, `status: draft`, or a
   stub. The user's own decision is a source: quote their words in the page and cite
   `user:YYYY-MM-DD`.
5. **Pages are rewritten, not appended to.** `wiki/_log.md` is the only append-only file.
6. **The wiki is its own repo**, outside every codebase it describes. Commit locally.

## What to write, and for whom

- **For a new agent reading cold.** Everything here — pages, plans, `ABOUT.md`, `README.md` — is
  written so an agent with no context can find a page, judge it from its filename, and stop after
  the direct answer. Refer to the user as "the user", never "you". The exception is `user-docs/`,
  written for a person by `/wiki:writeup` and regenerated rather than patched.
- **What the code can't say.** If a reader could get it faster from the code, don't write it. Write
  why it is the way it is, what was tried before, where docs contradict code, gotchas that cost a
  day, what broke last time and the real fix, and contracts between components.
- **Candidly.** The wiki is private, not a team artifact. Record what a shared wiki would sanitize
  out: what's still not understood, what gets forgotten every time, candid assessments of code,
  dead ends and what they ruled out.
- **Evergreen, by concept.** One idea per page, organized by concept rather than by ticket, event or
  source, densely linked, and rewritten as understanding grows. What a ticket teaches about a
  concept goes on that concept's page, where the next ticket's lessons will join it.

## Where it goes

| What | Where |
| --- | --- |
| A claim about code, a document, or a user decision | a page in `wiki/notes/` or `wiki/components/` |
| A ruled-out hypothesis | a note: a falsification is durable |
| A page that should exist but whose content isn't known | a stub (below) |
| A plan, a feature spec, in-flight status, dead ends in progress | a file in `plans/` (below) |
| A rule every future change must follow | a rule page linked from the `standards` hub (below) |
| Why the user asked; documents read that taught nothing | `wiki/_log.md` (`Wanted:`, `Read:`) |
| How you got there, step by step | nowhere |

- **Hubs** appear when a topic has two or more pages, or the user names a topic doc; `standards`
  ships with the template. Every page is linked from a hub, or from `_index.md` until its topic has
  one.
- **Stubs** (`status: stub`): title the concept or open question; the body says what should be added
  and what would settle it. No provenance, `volatility` or `verifiedOn` needed. Filling one is
  ordinary filing: retitle it to the claim, replace the body, drop `status`. A question that needs a
  plan to answer gets a plan file, which links to the stub.
- **Plans:** `plans/YYYY-MM-DD-<ticket-or-slug>.md`, dated by when the work started, from
  `_templates/plan.md`; `status` is `open`, `shipped` or `abandoned`. A plan holds the steps, an
  optional `## Done when` (acceptance criteria as checks), a work log, and links to the pages it
  produced. Shipped plans are kept; their durable findings must already live in `wiki/`.
- **Standards:** each rule is a note from `_templates/rule.md`, linked from the hub with one line on
  what it checks and where it applies. Rules come from the user's corrections during work (citing
  `user:YYYY-MM-DD`), guides already in a code repo (linked by URL, not restated), and examples the
  user calls "done right" (each proposed rule approved by the user). Never rules inferred from code
  alone, and never what a formatter or linter enforces.
- **Decisions before code:** when code implementing a decision page lands, check the page against
  it and add `repo` and `sourceCommit`; where the code deliberately differs, rewrite the page.

## Procedure

`/wiki:work`, `/wiki:ingest`, `/wiki:ask` and `/wiki:audit` run it; so does any agent filing outside
a skill.

1. **Name the claims.** One line each, atomic, present tense. For each, ask: could an agent get
   this by reading the cited code in a minute or two? Yes → don't file it. Gotchas and ruled-out
   hypotheses are the exception: they only look derivable once you know them.
2. **Find the neighbours.** `_index.md`, hubs, grep. Read every page on the same concept,
   component, or code path; mark each claim as extending, contradicting, or untouched.
3. **Contradiction pass.** Name every page each claim makes false, and any doc touching the claim
   that disagrees with the code. Nothing contradicted → say so in one line.
4. **Rewrite, then add.** Contradicted page → rewrite its title, direct answer and body (a
   "redraw", logged as `Redrawn:`). Same claim → fold it in. New idea → a new page from
   `_templates/`.
5. **Cross-component pass.** A claim about what one component relies on from another links the page
   for the other side, creating it as a stub if needed: *if that changes, this breaks*.
6. **Update the neighbourhood.** Reciprocal `## Related` links; re-read neighbours' titles and
   descriptions; link new pages from a hub, or `_index.md` until the topic has one; bump
   `updatedOn`.
7. **Log it.** One `_log.md` entry. Open plan → a `## Work log` line and the pages under
   `## Produced`.
8. **Lint and commit.** `python3 scripts/lint.py` to 0 errors; pre-commit blocks a commit that
   fails.
9. **Report** every file changed, one bullet each, redrawn pages first.

**Short form:** a single new claim with no neighbouring pages → steps 1, 2, 4, 6, 7, 8. Steps 3 and
5 are each one line: "nothing contradicted", "no other component".

## Page format

**Frontmatter fields:**
- `title` — the claim as a sentence; components are named instead.
- `description` — the question the page answers.
- `tags` — registered in `wiki/_tags.md`. Propose a new tag to the user rather than adding one.
- `updatedOn` — every edit.
- `status` — `draft` or `stub`; omit when settled.
- `volatility` — `timeless | slow | fast`; every type except hubs and stubs.
- `verifiedOn` — the last date the claim was checked against its source (code, document, or the
  user); omit if timeless. On a procedure, the last date it was run. Never a guess.
- Provenance, at least one: `repo` (path or org/repo; required when citing code), `sourceCommit`
  (required when bare `file:line` refs appear), `sources` (document URLs, `user:YYYY-MM-DD`),
  `derivedFrom` (pages a synthesis came from).

**Writing:**
- **Atomic.** If a page needs two titles, split it. Two pages that only make sense together →
  merge. Past ~200 lines, check for two ideas (hubs and lookup tables excepted).
- **The title is the claim, as a sentence, not a topic:** "The thumbnail cache is not cleared when
  an image is replaced", not "Thumbnails".
- **Filename** is the title in kebab-case, prefixed with the subsystem when that scopes it:
  `thumbs-cache-is-not-cleared-on-replace.md`.
- **Direct answer first:** 1–3 sentences a reader can stop after.
- **Self-contained:** readable cold from grep; link concepts inline rather than re-explaining them.
- **Last section is `## Related`:** `[slug](../notes/slug.md) — why to follow it`.
- **A procedure** has a `**Verify:**` line saying what success looks like.

**Linking:**
- Between pages: relative links, `[text](../notes/slug.md)`. No `[[wikilinks]]`.
- Don't store backlinks in frontmatter; a hand-maintained list goes stale. They're found by grep.
- Every link resolves; a page worth linking is worth creating, as a stub if need be.
- Pages in `wiki/` never link into `plans/` or `user-docs/`.
- Code: commit-pinned URLs, `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`. Bare
  `path/File.ext:line` only with `repo` and `sourceCommit` set, always the full repo path.

## Style

Bullets over prose. Every sentence states a claim. No hedging. State what is true now, not how you
found it. If a claim is unverified, say *unverified* and what would settle it.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues if
> the `id` parameter happens to be undefined."
>
> Good: `auth.ts:42` — `updateUser` doesn't guard against `id` being undefined; crashes on the
> anonymous-user path.
