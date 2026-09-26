# Agent conventions for this wiki

LLM-first knowledge base, written for agents to read. The reader's job, not a subject-matter
boundary, defines scope — everything the job leans on (domain mechanisms, local dev environment,
testing, language/framework conventions) belongs here whenever it's load-bearing for the work.
Add a hub for a new topic the same way you'd add one for a new domain area — hubs are entry
points into part of the knowledge, not the edge of it. The user's personal notes live in a
separate folder. Don't write personal or narrative notes here.

Structure follows [evergreen notes](https://notes.andymatuschak.org/z5E5QawiXCMbtNtupvxeoEX):
atomic, concept-oriented, densely linked. Notes are organized by their links, not by folders.

## Framing: map and territory

This wiki is the **map**; the code (`<CODE_REPO>`) is the **territory**. When they disagree, the
territory wins and the map gets redrawn. The vocabulary:

| Term | Meaning |
| --- | --- |
| **chart** | put knowledge onto the map (`/chart`) |
| **survey** | do a task in the territory using the map, then chart what it taught (`/survey <task>`) |
| **drift** | the territory changed since a note was verified (`scripts/drift.py`) |
| **blank region** | a link to a note not written yet: unexplored map, allowed |
| **field sketch** | a draft in `wiki/inbox/`, not yet verified |
| **atlas page** | a `type: hub` note |

## Layout

```
wiki/
├── _index.md         # entry point: hubs, how to search
├── _work-log.md      # newest-first table of work done: the dated snapshot record
├── _doc-changelog.md # newest-first table of which notes were added/edited and why
├── inbox/            # field sketches: half-formed notes not yet atomic or verified
└── <slug>.md         # every other note, flat
scripts/lint.py     # structural lint, offline; 0 errors required before committing
scripts/drift.py    # which notes' cited code changed since they were verified
skills/             # /chart, /survey, /pr-review, /verify-against-wiki, /prune-wiki — symlink into ~/.claude/skills/
_templates/note.md  # frontmatter + skeleton for a new note
```

- **Flat.** No topic folders. Relationships live in links, tags, and hub notes.
- **Filenames are claims or concepts in kebab-case**, e.g. `deploy-retries-are-not-idempotent.md`
  or `queue-worker-lock-is-per-partition.md`. An agent should be able to decide whether to open a
  file from its name alone. Prefix with the subsystem or domain when it scopes the claim.
- **Find notes** with `ls wiki/`, `grep -l "tags:.*<tag>" wiki/*.md`, or by following links from
  a hub. Find backlinks with `grep -l "](./<slug>.md)" wiki/*.md`. Backlinks are not stored in
  frontmatter because a hand-maintained list goes stale.

## Note types (`type:` in frontmatter)

| type | What it is | Example |
| --- | --- | --- |
| `concept` | an idea that's true regardless of which feature or domain it shows up in | `retries-must-be-idempotent` |
| `mechanism` | how a specific subsystem works | `webhooks-arrive-out-of-order` |
| `insight` | a discovered gotcha, gap, or pattern worth remembering | `fixture-factory-shares-mutable-state` |
| `reference` | a lookup table or file map | `service-file-map` |
| `question` | an open investigation, usually one per ticket: scope, status, proposed tickets, links to its findings | `checkout-latency-investigation` |
| `hub` | a structure note: curated links into a topic, with one line on why each matters | `testing` |

## Writing a note

- **Atomic, but granularity is a judgment call, not a fixed rule.** One idea per note — if a note
  needs two titles, split it. But don't over-fragment: if two notes are only meaningful read
  together (neither stands alone as a citable claim), merge them. Too broad and a new idea nested
  inside a note goes unnoticed, muddying what it's linked for; too fragmented and you fragment the
  link network, making connections harder to see.
- **Title states the claim** as a sentence ("A command is a request to record a fact, not a
  function call"), not a topic ("Commands").
- **Direct answer first.** The first 1–3 sentences state the claim so an agent can stop there.
- **Self-contained.** An agent landing cold from grep must understand the note without reading
  others. Link to a concept instead of re-explaining it. Link inline, where the dependency is
  ("breaks because [the lock is per partition](./queue-worker-lock-is-per-partition.md)").
- **End with `## Related`**: `[slug](./slug.md) — why to follow it`, one line each.
- **Before writing, grep for existing coverage** of the same concept. Extend a note only when it's
  the same claim; a related-but-distinct claim that stands alone gets a new note, linked both ways
  instead of duplicated. This kind of wiki can easily end up with three copies of the same primer
  if you skip this step.
- **Size.** Past ~200 lines, check whether the note holds two ideas. Hubs and references can be
  longer.

### Where new knowledge goes

- A new fact or gotcha → its own `insight` note, even if it's short. Then link it from the notes
  or hub it relates to. There are no append-only `quirks.md`/`glossary.md` logs, and a term's
  definition is a note too.
- Something half-understood or unverified → `wiki/inbox/`. Promote it to `wiki/` once it's atomic
  and checked against code.
- New ticket-driven research → a `question` note for the ticket, plus atomic `insight`/`mechanism`
  notes for each finding. Keep status, scope, plan, and proposed tickets in the question note and
  findings in their own notes. Every question note ends its body with a `## Work log`
  (`- YYYY-MM-DD — did X — outcome`, one line per milestone or dead end), just above `## Related`.
- After adding a note: link it from at least one hub or related note, so no note is orphaned.
- "The testing doc", "the deploy notes": a doc named by topic means that topic's hub. New
  knowledge on the topic becomes an atomic note linked from that hub. What was done goes in
  `_work-log.md`. If no hub exists for a topic, create one and link it from `_index.md`.

## When a ticket ships

1. Rewrite each finding still true after the fix as present-tense fact. Keep durable insights and
   drop the "proposed fix" parts.
2. Delete findings that the fix made obsolete. Git holds the history.
3. Delete the `question` note, or cut it to durable content and retype it as `hub` if the topic
   stays active.
4. Add a row to `wiki/_work-log.md`.

Notes evolve. They are rewritten as understanding changes, not appended to. The work log and doc
changelog are the wiki's only chronological records.

## Work log

`wiki/_work-log.md` is a newest-first table: `Ticket / topic | Date | Tags | Notes`. Add a row when
you open an investigation, ship a ticket, or make a structural change to the wiki. Use the ticket
ID when there is one, or a short topic name when there isn't. `Notes` links to the notes the work
produced. The work log answers "what was worked on when" at the task/ticket level. Notes answer
"what is true now".

## Doc changelog

`wiki/_doc-changelog.md` is a newest-first table: `Date | Note(s) | Why`, one row per charting pass
(not per task). Where the work log groups by ticket/topic and can span many notes, the doc
changelog groups by what happened to the map itself: which notes were added, extended, or redrawn
(contradicted and rewritten), and the one-line reason. Use it to answer "what changed in the map
recently" without reading commit history. Within a row's `Note(s)` cell, group notes by how they
changed — `New:`, `Extended:`, `Redrawn:`, `Deleted:` — so a pass touching notes in different ways
doesn't collapse into one ambiguous value. Add a row alongside every work-log entry that touches
notes; a pass that only adds one note can combine both into a single terse doc-changelog row.

## Frontmatter

```yaml
---
title: <claim as a sentence>
description: <what question this answers, so an agent can decide whether to read it>
type: concept | mechanism | insight | reference | question | hub
team: <your team or project name>
verifiedOn: YYYY-MM-DD   # last date the content was confirmed against source code
updatedOn: YYYY-MM-DD    # last date this file was edited, for any reason
sourceCommit: abc1234    # commit that bare `File.ext:line` refs resolve against (omit if none)
tags: [<domain-or-topic>, <type>, <ticket>, <topics...>]
---
```

- **Bump `updatedOn` on every edit.** Bump `verifiedOn` only when you actually re-checked the
  claims against code.

Start from `_templates/note.md`.

## Drift: verify on read

Verify a note when you are about to rely on it, not on a schedule.

- `scripts/drift.py <slug>...` checks each cited file between the note's commit and
  `origin/master` (it never fetches; `git fetch` first if `origin/master` is old):
  - `fresh`: the file is unchanged. `moved`: the file changed, but the cited lines didn't.
  - `touched`: a change overlaps the cited lines, the file changed and the note cited no lines, or
    a backticked symbol vanished from the cited file (`symbol-gone`).
- After confirming a `touched` note, whether it's still true or you redrew it: re-pin its commits
  and line ranges to `origin/master` and bump `verifiedOn`. A false alarm then costs attention
  once.
- `scripts/drift.py` with no arguments is the full sweep. It lists every drifted note and edits
  nothing. Run it before starting work in a domain.
- Drift can't see claims that cite no lines ("no terminal states anywhere"). `verifiedOn` age is
  the signal there. Verify such a claim in code before acting on it.

## Tags

Lowercase kebab-case. Every note has its type and a domain or topic tag when applicable, plus the
ticket ID when relevant (`#PROJ-1621`). Not every note is domain-specific — a general
engineering-environment or tooling note just skips domain tags. Add rail/topic tags freely. Tags
are the cross-cutting search: an agent whose task doesn't map to one hub should find everything
relevant by tag.

## Linking

- **Between notes:** relative `[text](./slug.md)`, not `[[wikilinks]]`. These render in Obsidian
  and on GitHub. A link to a note that doesn't exist yet is a blank region: allowed, and listed by
  `lint.py`. Write the note when the topic next comes up.
- **To code:** a commit-pinned GitHub URL, `https://github.com/<org>/<repo>/blob/<commit>/<path>#L<line>`.
  Never use a repo-relative path. Bare `path/File.ext:line` shorthand is allowed only when
  `sourceCommit` is set. Write the full repo path: `drift.py` can't track an ambiguous basename
  like `Handler.hs:287`.

## Style

Write findings as `file:line — claim. consequence.` Bullets are preferred over prose. Cut hedging
("it's worth noting", "might potentially", "could be an issue"): state the claim or leave it out.
Cite `file:line`; don't paste the code block. State what's true now, not how you found it —
diagnosis steps ("checked X, ruled out Y, found Z") belong in `_work-log.md`, not the note. Keep
ticket IDs out of the claim's prose — `tags` and `sourceCommit` already carry that provenance;
write the claim as a present-tense fact, not an event.

> Bad: "It's also worth noting that the `updateUser` function could potentially run into issues
> if the `id` parameter happens to be undefined, which might not be handled correctly."
>
> Good:
> - auth.ts:42 — `updateUser` doesn't guard against `id` being undefined; crashes on the
>   anonymous-user path.

> Bad: "While investigating PROJ-1234 we found that after checking the retry logic and ruling out
> the queue, the real cause turned out to be that `settle` runs twice."
>
> Good:
> - `settle` isn't idempotent: paymentprocessing/Settle.hs:88 runs the debit twice under retry.

## Reporting back

After any change to this wiki, always report the files changed plus a 1–2 line summary of what
changed, in the same style:

> Bad: "I went ahead and made some updates to a few of the notes to reflect the new findings about
> the refund flow, and also cleaned up some links that seemed a bit off."
>
> Good:
> - `refund-double-credit.md` — added fix shape (`everReachedReadyToSendOrSent` flag); bumped
>   `verifiedOn`.
> - `_work-log.md` — added PROJ-1621 row.

## Setup

This is a template. Before using it:

1. Replace `<CODE_REPO>` above (and throughout `skills/*/SKILL.md`) with the path to the codebase
   this wiki maps, e.g. `~/repos/my-service`.
2. Replace `<your team or project name>` in frontmatter examples with your actual team/project.
3. Fill in `wiki/_index.md` with your first hub(s) as they emerge — don't pre-build a hub
   structure before you have notes to put in it.
4. `ln -s "$PWD"/skills/* ~/.claude/skills/` to install the skills.
