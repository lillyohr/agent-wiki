# commonplace — rewrite spec

> **Historical design document.** Describes the design as planned on 2026-09-26, and the reasoning
> behind it. `AGENTS.md` is the operating schema — where the two disagree, **`AGENTS.md` wins** and
> this file is out of date. Kept because rules age badly and reasons age well: the schema says what
> to do, this says why, which is what stops a future reader "simplifying" a rule that exists for a
> reason.

Target state for converting this repo from a work-repo wiki template into an agent-first personal
commonplace book. Written to be reviewed before implementation, then deleted (or folded into
`AGENTS.md`) once the rewrite lands.

Current repo has **zero commits** — everything is staged, nothing is committed. There is no history
to preserve and no migration to perform. We write the target state directly.

---

## 1. Name and vocabulary

**Project name: `commonplace`.** A commonplace book is a personal, curated, cross-referenced
compilation of everything one is interested in, indexed and kept over a lifetime — the historically
exact term for what this is.

The map/territory metaphor is **removed entirely and not replaced.** It earned its keep when there
was one repo to be the territory; across unrelated interests there is nothing for it to point at,
and every skill paid to re-teach it. Plain operational language instead — the same choice Karpathy's
spec makes (ingest / query / lint).

| Was | Now |
| --- | --- |
| chart | **clip** (source → `raw-notes/`) and **ingest** (`raw-notes/` → wiki) |
| survey | **ask** |
| drift | (verification, § 7) |
| blank region | **wanted note** |
| field sketch | *removed* — `raw-notes/` is the only queue |
| atlas page | **hub** |
| map / territory | *removed* |

---

## 2. Layout

```
commonplace/
├── AGENTS.md                 # the schema. The ONLY file the human writes.
├── README.md
├── raw-notes/                # sources. Agent-written, immutable, never swept from elsewhere.
├── agent-wiki/               # agent-owned knowledge
│   ├── _index.md             # entry point: hubs + how to search
│   ├── _log.md               # append-only, one entry per operation
│   ├── _tags.md              # controlled tag vocabulary (lint-enforced)
│   ├── sources/              # type: source — one page per ingested raw note
│   ├── entities/             # type: entity — people, books, tools, repos, places
│   ├── notes/                # type: concept | mechanism | insight | reference | question
│   └── hubs/                 # type: hub — topic entry points
├── user-docs/                # agent-authored, human-read, regenerable. Written only by /doc.
├── scripts/
│   ├── lint.py               # structural, offline, deterministic
│   └── drift.py              # code mode only
├── skills/
│   ├── clip/ ingest/ ask/ review/ prune/ doc/
│   └── code/
│       ├── pr-review/        # + start-review.sh
│       └── verify-against-wiki/
└── _templates/
    ├── note.md  source.md  entity.md  hub.md  raw.md
```

**On `notes/` being the big bucket.** It will hold ~80% of pages and that is accepted. The win from
type folders is lifting `sources/`, `entities/` and `hubs/` *out* — those are the high-volume
clutter (one source page per ingest, one entity page per person/book/tool). Navigation inside
`notes/` leans on `_index.md`, `_tags.md`, and hubs, as it always would have.

**Type folders are not topic folders.** The "no topic folders" rule survives: nothing is filed by
subject. A note's subjects live in its tags and in the hubs that link it.

---

## 3. Invariants

These are the load-bearing rules. Everything else is detail.

1. **Inside `commonplace/`, the only file the human writes is `AGENTS.md`.** Every other file is
   agent-authored. The human's interface is conversation and the schema.
2. **Nothing enters `raw-notes/` unless the user asks for it.** The agent never decides a
   conversation was interesting. This instruction is the anti-bloat gate; it replaces the old
   "load-bearing for the job" scope rule.
3. **`raw-notes/` is never edited in place.** One exception: a hand-dropped file is normalized on
   first touch, before its first ingest. After that, immutable.
4. **Immutable means "never rewritten", not "kept forever."** A raw note may be deleted; git holds
   the history. It may never be silently altered, because that breaks deterministic re-ingest.
5. **Never hand-edit `agent-wiki/`.** To correct a page: fix the source, or fix `AGENTS.md`, then
   re-ingest. This is the single most important operational convention.
6. **Every wiki note has provenance** — at least one non-empty `sources:`, `repo:`, or
   `derivedFrom:`. Lint-enforced.
7. **A raw file cited through a note's provenance chain cannot be deleted.** Lint-enforced.
8. **An LLM conversation is never a source.** It can generate claims and questions; it cannot ground
   them. Claims out of one get a real source attached or are filed `status: draft` / as a `question`
   note. If the chat cited something, clip *that*.
9. **`user-docs/` is derived and regenerable.** Nothing in `agent-wiki/` may cite it. Lint-enforced.
10. **`~/notes/` (personal, outside the repo) is read-only and never swept.** The agent reads a
    specific file only when the user names it, and never writes there.
11. **Notes are rewritten as understanding changes, not appended to.** `_log.md` is the only
    append-only file in the repo.

---

## 4. Where things go

### 4.1 Decomposing a conversation

A conversation is already a processed artifact — co-authored, responsive to your question, arriving
half-digested. So most of it belongs in neither layer.

| Part | Destination |
| --- | --- |
| A claim about the world | `notes/` — requires a real source (invariant 8) |
| A claim about your code | `notes/` with `repo:` + `sourceCommit:`. **Nothing to `raw-notes/`** |
| Why you were asking | `_log.md` — the `Wanted:` line |
| A hypothesis you ruled out | `notes/` — a falsification is durable knowledge |
| How you got there, in order | `_log.md`, or nowhere |
| A verbatim explanation worth re-reading | `raw-notes/` — the only real case, and it is rare |

**The test for keeping anything raw:** *would re-reading it produce something the notes don't already
have?* If yes, there is un-extracted value and you may later disagree with your own extraction. If
no, the notes are the extract and the original is hoarding.

**Code conversations are the easy case.** A commit is already an addressable, durable source of
truth, so debugging sessions produce nothing for `raw-notes/` — clipping the transcript would
preserve a derivative of something that already exists in better form.

### 4.2 Filing (the shared procedure)

Lives **once** in `AGENTS.md` and is referenced by `/ingest`, `/ask`, and `/prune`. The current repo
duplicates this procedure verbatim across `chart` and `survey`; that is a maintenance bug and is
fixed by this rewrite.

1. **Name the claims.** One line each, atomic, present tense.
2. **Find the neighbours.** Search `_index.md`, `_tags.md`, and by keyword. For each claim, say which
   existing notes it *extends*, *contradicts*, or *leaves untouched*.
3. **Contradiction pass (non-skippable).** For every claim, explicitly name every existing note it
   makes false. This is the primary staleness mechanism in the system (§ 7).
4. **Redraw, then add.** Contradicted → rewrite. Extended → fold in. New → new note from template.
5. **Cross-domain pass.** For every `concept` note touched, search `notes/` for structurally
   analogous notes **outside this note's tags**. Link only if you can state *what transfers* and the
   claim is falsifiable. "Both involve feedback loops" is not a link.
6. **Update the neighbourhood.** Reciprocal `## Related` links, hub linkage, `updatedOn` bumps.
7. **Log it.** One `_log.md` entry (§ 6.2).
8. **Lint.** `scripts/lint.py` must report 0 errors.
9. **Report.** Every file changed, one bullet, redrawn notes first.

---

## 5. Types and frontmatter

### 5.1 Types

| type | Folder | What it is |
| --- | --- | --- |
| `source` | `sources/` | one page per ingested raw note: summary, key claims, contradictions |
| `entity` | `entities/` | a thing in the world: person, org, book, tool, product, place, repo |
| `concept` | `notes/` | an idea true regardless of where it shows up |
| `mechanism` | `notes/` | how a specific system works (a codebase, a body, a bureaucracy) |
| `insight` | `notes/` | a non-obvious claim, gotcha, or falsification you formed |
| `reference` | `notes/` | a lookup table or map |
| `question` | `notes/` | an open investigation; carries its own `## Work log` |
| `hub` | `hubs/` | curated entry point into a topic, one line per link on why it matters |

`entity` and `source` are new. `mechanism` is retained but redefined away from code. `question` is
retained but detached from tickets. Karpathy's `synthesis` type is deliberately **not** adopted — a
filed answer is a note of whatever type fits, and `user-docs/` covers human-facing artifacts.

### 5.2 Frontmatter

```yaml
# ── all pages ──────────────────────────────────────────────
title:        # notes: the claim as a sentence. entities/sources: the name.
description:  # what question this answers, so an agent can decide whether to open it
type:         # one of the eight above
tags:         # must all be registered in _tags.md
updatedOn:    # bumped on every edit, for any reason
status:       # settled | draft        (default: settled)

# ── claim-bearing (concept|mechanism|insight|reference|entity) ──
volatility:   # timeless | slow | fast
verifiedOn:   # last date the claim was actually re-checked
              # required unless volatility: timeless

# ── provenance: at least ONE must be non-empty ──────────────
sources:      # [../sources/<slug>.md, ...]
derivedFrom:  # [../notes/<slug>.md, ...]   for notes synthesized from other notes
repo:         # path or org/repo            code notes only
sourceCommit: # short sha                   code notes only; requires repo

# ── type: source only ───────────────────────────────────────
raw:          # ../../raw-notes/<file>      required; must exist
origin:       # url | file path | book citation | "conversation"
captured:     # date clipped
```

**Removed:** `team`. **Added:** `volatility`, `status`, `sources`, `derivedFrom`, `repo`, `raw`,
`origin`, `captured`. `sourceCommit` survives but is now code-mode only and paired with `repo`.

---

## 6. The three meta files

### 6.1 `_tags.md` — controlled vocabulary

Lint **errors** on any tag not registered here. This prevents the specific failure that breaks
tag-based retrieval across unrelated domains: `ml` / `machine-learning` / `ai` coined in three
separate sessions.

```markdown
## Domains
- coffee — extraction, gear, roasting
- machine-learning — not: ml, ai
- distributed-systems

## Types
- concept, mechanism, insight, reference, question, hub, source, entity
```

Parsed as `^- ([a-z0-9-]+)`. Adding a tag is a deliberate act: it means declaring a new interest.

### 6.2 `_log.md` — append-only, one entry per operation

Replaces both `_work-log.md` and `_doc-changelog.md`. Without tickets, "what I did" and "which notes
changed" are the same event. The `Wanted:` line is where intent lives — the thing a wiki note can
never tell you, at one line instead of a transcript.

```markdown
## [2026-09-25] ingest | Hoffmann, "The Best Espresso"
Wanted: diagnosing sour shots, third attempt — first two blamed the grind
New: espresso-channeling.md, preferential-flow.md
Extended: extraction-yield.md
Redrawn: grind-size-dominates.md — superseded; channeling is the larger term
```

Ops: `clip`, `ingest`, `ask`, `audit`, `prune`, `writeup`. Greppable per Karpathy's tip:
`grep "^## \[" _log.md | tail -5`.

### 6.3 `_index.md` — entry point

Lists hubs with one line each, open `question` notes, and the search recipes. Lint **warns** past
300 lines; at that point it shards into per-folder indexes (`sources/_index.md` etc.), which is why
type folders were chosen.

---

## 7. Verification

Deliberately minimal. A single `verifiedOn` treated all claims as equally perishable; they are not:

- **timeless** — a proof, a book's plot, a concept understood. Verification is meaningless.
- **slow** — the state of a field, someone's job, "best X under $500". Months to years.
- **fast** — a library API, a price, your own repo's code. Mechanically checkable.

**Primary mechanism: contradiction-on-ingest** (filing step 3, non-skippable). Staleness in a
personal wiki is caught the moment a new source disagrees with an existing note — not by scheduled
checking. It requires no tooling and it is free, because the neighbouring notes are already open.

**Secondary: volatility-aware age warnings** in `lint.py`. `timeless` never warns; `slow` warns past
365 days; `fast` warns past 90 days.

**Not built:** link-rot checking, content hashing, numeric confidence scores. The last is rejected on
principle — the LLM-Wiki-v2 comment thread calls them false precision and that is correct. The
others are premature at zero notes; build them when the lack is felt.

The cost of a stale note here is believing something mildly outdated. It is not a broken deploy, and
this subsystem deserves less engineering than it had.

---

## 8. Skills

| Skill | Reads | Writes | Purpose |
| --- | --- | --- | --- |
| `/clip <url \| path \| this conversation>` | the thing | `raw-notes/` | Fetch or record a source, normalized. No wiki churn. Dedups against existing raw notes and says so. |
| `/ingest [source]` | `raw-notes/` | `agent-wiki/` | Promote from the queue. Runs the § 4.2 filing procedure. |
| `/ask <question>` | `agent-wiki/` | `agent-wiki/` (optional) | Query, synthesize with citations, optionally file the answer back. |
| `/audit` | `agent-wiki/` | — | Semantic lint: contradictions, stale claims, concepts mentioned without a page, missing cross-refs, gaps. Plus the cross-domain sweep (§ 8.1). Reports; does not edit. |
| `/prune` | `agent-wiki/`, `raw-notes/` | both | Trim notes to atomic claims; squash/drop raw notes (§ 8.2). |
| `/writeup <request>` | `agent-wiki/` | `user-docs/` | The only writer of `user-docs/`. Explicitly-requested only — invisible to every other skill. |
| `/pr-review <pr>` | a repo | — | **Code mode.** Guided PR walkthrough. |
| `/verify-against-wiki` | a repo | — | **Code mode.** Check a diff against the wiki. |

Splitting `clip` from `ingest` is Karpathy's own practice (one source at a time, staying in the
loop) and it makes `raw-notes/` the queue: unprocessed = not yet ingested. Cheap to add, deliberate
to promote, and things may sit unprocessed forever — Ahrens' "permission to discard" preserved.

### 8.1 Cross-domain linking

The structural weakness of a broad wiki: connections normally come from shared *entities*, and
unrelated domains share none. But they share *concepts*. So the mechanism targets concept notes
specifically, at two moments:

- **Write time** (`/ingest`, `/ask`): filing step 5.
- **Sweep** (`/audit`): find concept notes with zero cross-tag links and propose pairings.

Both are needed — write-time alone misses every connection whose second half is written later, which
is most of them. The quality bar in both cases: **state what transfers, falsifiably**, or don't link.

### 8.2 Pruning `raw-notes/`

- **Protected:** any raw file reachable through a note's provenance chain. Lint-enforced (invariant
  7). That is your fixable upstream.
- **Squashable:** near-duplicates and also-rans. Five clips on one topic, two cited → the other three
  collapse into one "also read" entry retaining their origins.
- **Droppable:** stale queue items — clipped long ago, never ingested, no longer wanted.
- **Never in place:** a squash writes a new file and logs the deletion (invariants 3, 4).

Cheaper than pruning: `/clip` dedups at capture time.

---

## 9. `scripts/lint.py` — rewrite

Stays offline, deterministic, exit 1 on errors only. Path root changes from `wiki/` to
`agent-wiki/`, and it must walk subfolders.

**Errors**

1. Missing or malformed frontmatter.
2. Missing/empty required key for the page's type (§ 5.2).
3. Unknown `type`; or `type` inconsistent with its folder.
4. Tag not registered in `_tags.md` (with a nearest-match suggestion).
5. `## Related` is not the last section (non-meta pages).
6. `question` note without a `## Work log` section.
7. Orphan: no inbound links (non-meta, excluding `sources/`).
8. `[[wikilink]]` syntax used; or a body link escaping `agent-wiki/`.
9. `type: source` with a missing `raw:` or a `raw:` pointing at a nonexistent file.
10. No provenance: `sources`, `derivedFrom`, and `repo` all empty.
11. A raw file reachable through provenance that does not exist on disk.
12. `volatility` missing or invalid on a claim-bearing type.
13. `verifiedOn` missing when `volatility` is not `timeless`.
14. `sourceCommit` without `repo`.
15. Anything in `agent-wiki/` citing `user-docs/`.

**Warnings**

1. `verifiedOn` older than the volatility budget (`slow` 365d, `fast` 90d).
2. Only one inbound link.
3. Over 200 lines and not `hub`/`reference`/`question`.
4. `_index.md` over 300 lines — time to shard.
5. `status: draft` count.
6. A `concept` note with no cross-tag link.
7. A raw note never ingested and older than 90 days.

**Info:** wanted notes (links to pages not yet written — allowed, they mark unexplored ground),
plus totals.

Relative links become `../notes/foo.md` across folders, so the current blanket ban on `../` is
relaxed to: allowed within `agent-wiki/`, rejected outside it. Raw files are reached via the `raw:`
frontmatter key, never via a body link.

## 10. `scripts/drift.py` — demote

Survives for code mode only. One required change beyond paths: **`CODE_REPO` moves from an
environment variable to a per-note `repo:` field.** One env var was right for one work repo and is
wrong for several personal ones; `drift.py` now groups notes by their declared repo and runs a pass
per repo.

---

### 10.1 Keeping the code seam clean

A future code-first variant is a **fork**, not a mode flag — conditionals in every skill are what
made the original template awkward for personal use. To keep that fork a delete rather than surgery,
code coupling stays confined to exactly three surfaces:

- `skills/code/`
- `scripts/drift.py`
- the `repo:` / `sourceCommit:` frontmatter pair

Nothing code-specific may leak into `AGENTS.md`'s invariants, the filing procedure, or `lint.py`'s
core checks. Lint may validate the `repo`/`sourceCommit` pair (check 14) but must not assume a note
has them.

## 11. Delete list

- `wiki/` — already removed on disk, still staged. Replaced by `agent-wiki/`.
- `wiki/_work-log.md`, `wiki/_doc-changelog.md` — merged into `_log.md`.
- `agent-wiki/inbox/` — `raw-notes/` is the only queue; uncertainty is `status: draft`.
- `skills/chart/`, `skills/survey/` — replaced by `clip` / `ingest` / `ask`.
- All map/territory sections and vocabulary in `AGENTS.md` and `README.md`.
- The `team:` frontmatter field, and its `REQUIRED` entry in `lint.py`.
- The duplicated filing procedure and duplicated "Where it goes" tables (3 copies) — one canonical
  copy in `AGENTS.md`.
- The `<CODE_REPO>` / `<WIKI_ROOT>` placeholder scheme (49 references) — this stops being a template.

## 12. Implementation order

1. **Scaffold** — create the folder tree; move `pr-review` and `verify-against-wiki` under
   `skills/code/`; delete what § 11 lists.
2. **`AGENTS.md`** — full rewrite. Invariants, types, frontmatter, the canonical filing procedure,
   the § 4.1 conversation table, writing style (the existing style section survives largely intact).
3. **Meta files** — `_index.md`, `_log.md`, `_tags.md` skeletons.
4. **Templates** — `note.md`, `source.md`, `entity.md`, `hub.md`, `raw.md`.
5. **`lint.py`** — rewrite to § 9. Must pass clean against the empty scaffold.
6. **Skills** — `clip`, `ingest`, `ask`, `audit`, `prune`, `writeup`, each referencing `AGENTS.md`
   rather than restating it.
7. **`drift.py`** — per-note `repo:`; code-mode scoping.
8. **`README.md`** — rewrite.
9. **Commit** the whole thing as the initial commit.

**Requires your action, not mine:**

- Renaming the directory `~/Documents/wiki-template` → `~/Documents/commonplace`.
- Re-running `ln -s "$PWD"/skills/* ~/.claude/skills/` — the old symlinks will point at renamed and
  deleted skills.
- Deciding where `~/notes/` (personal, outside the repo) actually lives, if it doesn't yet.
