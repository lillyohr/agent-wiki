# fieldnotes — code-first fork spec

> **Design document for a fork not yet built.** Describes fieldnotes as planned on 2026-09-26.
> Nothing here is implemented. The operating schema of whatever gets built will be that repo's own
> `AGENTS.md`; this file is the reasoning that led to it, not a description of anything that exists.

**Name: `fieldnotes`.** A field notebook is what you keep while working inside a system you didn't
design: observations recorded as you go, provisional, yours. Sibling practice to a commonplace book
— one synthesizes ideas, the other observes in the field. The original template was already
reaching for this; it called inbox drafts "field sketches."

A delta against `~/Documents/commonplace/SPEC.md`. Everything not listed here is unchanged: the
invariants, the filing procedure, the frontmatter core, the tag registry, the merged log, type
folders, and `lint.py`'s structural checks all carry over as-is.

Starting point is this repo at `ac267ba` — the original single-repo template. The fork is "carry
commonplace's improvements back, then flip what was personal-specific."

> **Note on the fork.** §3 (no raw layer) is the first *structural* divergence between the two
> templates rather than a difference of framing. It validates keeping them as separate forks: a
> mode flag on one codebase would now have to branch on whether a raw layer exists at all.

---

## 1. Purpose and scoping

**Not only for work.** A fieldnotes wiki covers any codebase you work in and keep coming back to:
an employer's service, your own side project, an open-source repo you contribute to. The pattern
is the same in all three — you are building durable understanding of a system, and in two of the
three you didn't write it and don't control it.

Open-source contribution is arguably the strongest case: you have no institutional memory, no
colleague to ask, and the landmines are undocumented by definition. "What do the maintainers
actually want", "why was this rejected last time", "which tests are flaky" — none of that is in
the repo, and all of it is expensive to rediscover.

**One wiki per body of work, not per repo.** A single service or project gets its own; a monorepo
or a microservice fleet gets one per area you work in, which may span several repos.

**Scope by durable ownership, not current assignment.** A wiki per area you keep returning to, not
per ticket stream or per PR. The failure this avoids: two wikis covering the same service, with
overlapping notes and no way to link between them. Cross-wiki linking is not supported, and
bolting it on is where people end up reinventing a graph database.

Within a wiki, the original template's scoping rule returns — it was right, and commonplace had to
discard it: **the reader's work, not a subject-matter boundary, defines scope.** Domain mechanisms,
dev environment, testing, language conventions — all in, whenever they're load-bearing.

## 2. The structural difference

**The codebase is the raw layer, and there is no other one.** Code is already immutable,
addressable, and diffable by commit. Non-code sources live in the systems that own them — Notion,
Confluence, Jira, GitHub — reachable over MCP or pasted in directly. Neither needs a local copy.

**`raw-notes/` is retired.** No folder, no queue, no `/clip`.

| | commonplace | code-first |
| --- | --- | --- |
| Raw layer | `raw-notes/`, user-curated | the repo(s) + the systems that own the docs |
| Central loop | `/ingest <source>` | `/survey <task>` |
| Dominant provenance | `sources:` → clipped file | `repo` + `sourceCommit` + `file:line` |
| Provenance is | human-asserted | machine-checkable |
| Anti-bloat gate | nothing enters unasked | load-bearing for the job |
| Queue | `raw-notes/` | none — ingest is synchronous |

**A PR or debugging session is never a source.** The code is already the source of truth; recording
the conversation would preserve a derivative of something that exists in better form. This carries
over from commonplace's conversation-decomposition table unchanged.

## 3. Sources without a raw layer

Retiring `raw-notes/` removes the **fixable upstream** — the frozen local copy that made "correct
the source, never the wiki" mechanically true. That has to be replaced deliberately, not ignored.

**What replaces it:**

- **For code:** nothing needs replacing. `repo` + `sourceCommit` is a stronger upstream than a
  frozen copy ever was, and `drift.py` reads it.
- **For a doc in Notion/Confluence/Jira:** the upstream is the live document. It is **mutable and
  remote** — it can be edited, moved, or deleted, and you will not be told. This is the link-rot
  problem commonplace deferred; here it is unavoidable, so it gets designed for rather than
  ignored.
- **For pasted content:** there is no upstream at all. The source page is the only record.

**Consequence: source pages must quote, not summarize.** With no local copy, a summary cannot be
re-derived if the upstream changes or disappears. So `type: source` pages carry verbatim excerpts
of the passages the claims rest on — enough that a future reader can tell whether the current
upstream still says the same thing. Source pages are exempt from the 200-line limit for this
reason.

This is a genuine trade, and the right side of it for a work wiki: a local copy of a Confluence
page is a shadow that silently diverges from the version the team maintains. Better to point at the
live document and keep a faithful excerpt of what it said when you read it.

**Code never gets a source page.** `repo` + `sourceCommit` is its provenance. Source pages are for
documents only — otherwise you would write one per file you read.

### 3.1 `sources/` is also the consumption ledger

Retiring `raw-notes/` also removed the answer to *"what have I already read?"* — previously
`ls raw-notes/`. That matters mainly for recording a **negative result**: a doc you read that
taught you nothing is worth knowing about, because otherwise you read it again in four months.

**So a source page is written every time a document is read, including when it yields nothing.**
`ls sources/` is then the ledger, and `grep -l "origin: <url>" sources/*.md` answers "have I seen
this?" No third meta file: `_log.md` stays the chronology (when, and *why* via `Wanted:`),
`sources/` is the index (what, from where, what it yielded). This is the same split that already
exists elsewhere, using files that already exist. Append-only side ledgers stay banned — they rot.

**`type: source` frontmatter:**

```yaml
---
type: source
origin:     # URL — Notion page, Confluence page, Jira ticket, PR
fetchedOn:  # the date the content below was read
via:        # mcp:notion | mcp:confluence | paste | web
outcome:    # filed | nothing-new | superseded
---
```

`raw:` is gone. `fetchedOn` is what ages: a source read eight months ago is not evidence about what
that page says today.

**Shape, `outcome: filed`:**

```markdown
# <Document title>

**What it is:** one line — what this document is and whose view it represents.

## Excerpts
> verbatim passage the claims rest on
— grounds [page](../notes/page.md)

## Key claims
- claim — filed as [page](../notes/page.md)
- claim — contradicts [page](../notes/page.md); the code wins, page redrawn

## Related
```

**Shape, `outcome: nothing-new`** — five lines, and exempt from the excerpt requirement, since
there is nothing to preserve:

```markdown
# <Document title>

**What it is:** one line.
**Nothing new:** already covered by [a](../notes/a.md), [b](../notes/b.md). Re-check only if edited.

## Related
```

`outcome: superseded` is the third case and the most useful of the three: the document is out of
date relative to the code. Record which claim is wrong and which page states what is actually true
— that is a finding, not a null result.

## 4. Verification — promoted

The one place commonplace's reasoning inverts. There, a stale note means believing something mildly
outdated; here it means a broken deploy.

- **`drift.py` returns to the centre.** Verify a note when you are about to rely on it, not on a
  schedule. `/survey` step 2 drift-checks every note it plans to act on, and the `touched` /
  `symbol-gone` handling from the original template comes back in full.
- **`volatility` stays but skews.** Nearly everything is `fast`. It still earns its place for
  domain invariants that outlive the code ("retries must be idempotent" is `timeless`), and the
  distinction is what stops the whole wiki being one undifferentiated staleness warning.
- **`fetchedOn` gets its own budget.** A doc-sourced claim older than ~180 days is re-read before
  being relied on. This is the cost of having no frozen copy, and it is the honest price of §3.
- **Contradiction-on-ingest keeps its job and gains a second**: catching where the repo's own docs
  disagree with the repo's code.

**The rule, kept; the metaphor, dropped.** "When the wiki and the code disagree, the code wins and
the note gets rewritten" is load-bearing here in a way it wasn't for a personal wiki. The
map/territory framing around it is not — it cost every skill a paragraph to re-teach. `drift` and
`survey` stay as plain operation names, not metaphor vocabulary.

## 5. Types

Carried over: `concept`, `mechanism`, `insight`, `reference`, `question`, `hub`, `source`.

| Type | Change |
| --- | --- |
| `entity` → `component` | Folder `entities/` → `components/`. One page per service, module, external dependency, or team. In a microservice wiki this is the backbone. |
| `question` | Returns to ticket-shaped: one per ticket, with the original template's "when a ticket ships" lifecycle restored verbatim. Keeps its `## Work log`. |
| `source` | Reshaped per §3: quotes rather than summary, no `raw:`, exempt from the line limit. Written for every document read, including null results, so `sources/` doubles as the consumption ledger. Code never gets one. |

**New — `procedure`** (`notes/`): how to do X. Deploy, run tests against staging, reproduce
locally, roll back. Imperative rather than declarative, and it goes stale differently — a step
silently stops working rather than a claim becoming false.

```yaml
---
type: procedure
volatility: fast
verifiedOn: 2026-09-26   # the last date this was actually RUN, not read
---
**When:** the situation that calls for this.
**Preconditions:** what must be true first.
1. …
**Verify:** what you should see if it worked.
**If it fails:** the first thing to check.
```

`verifiedOn` on a procedure means *executed*. A procedure verified by reading is unverified.

**No `decision` type.** ADRs conventionally supersede rather than rewrite, which contradicts
invariant 11. A decision is a `concept` or `mechanism` note stating what is true now; git holds
what it used to say. One rule, no exception, no second history mechanism.

## 6. Cross-component contracts

Replaces commonplace's cross-domain pass, which would fire on every note here and find noise —
inside one codebase everything shares a domain.

The analogue that matters: **one component's assumption versus another's guarantee.** That is where
bugs live, and in a monorepo it is the single highest-value link type.

- **Write time** (filing step 5): when a note states what a component assumes, expects, or relies
  on from another, link the page describing the other side. No such page → a wanted note worth
  writing.
- **Sweep** (`/audit`): `component` pages whose stated guarantees nothing links to, and `mechanism`
  notes that assume behaviour no page documents.

Same bar as commonplace: state what transfers, falsifiably. Easier here — a contract mismatch is a
concrete prediction: *if that changes, this breaks.*

## 7. Skills

| Skill | Status | Note |
| --- | --- | --- |
| `/survey <task>` | **restored** | The central loop: orient, drift-check, plan, do the task, file what it taught. |
| `/ingest <url \| paste>` | reshaped | Absorbs `/clip`. Pulls a doc over MCP or takes pasted content, writes a source page, then files. One step, no queue. **Always writes the source page**, even when the doc yields nothing — that's the ledger (§3.1). Dedups on `origin` first. |
| `/ask` | unchanged | |
| `/audit` | adjusted | Cross-component sweep replaces cross-domain. Folds in `drift.py`. Flags source pages past their `fetchedOn` budget. |
| `/prune` | simplified | No raw queue to squash; pages only. |
| `/writeup` | unchanged | Onboarding docs, handover notes, design write-ups. |
| `/pr-review` | **promoted** | First-class, out of `skills/code/`. |
| `/verify-against-wiki` | **promoted** | First-class, out of `skills/code/`. |
| `/add-source` | **ported** | Register a new MCP connection or source kind: probe it, find its stable identifier, map it to the schema, wire it into `/ingest`. Run once per connection. Written in commonplace first (`skills/add-source/`); the fieldnotes variant drops the `/clip` references and registers `via:` tokens per §3. |
| `/onboard` | **ported, extended** | Cold start: you cloned this and don't know what it is. Installs skills, seeds `_tags.md`, explains the loop, leaves one next action. Returning mode reports shape and staleness. Three additions here — below. |
| `/clip` | **retired** | Merged into `/ingest`. |

Ten skills, no `skills/code/` subfolder — this whole template is code mode. The flip side of
§10.1 in the commonplace spec: what was quarantined there is the main body here.

`/add-source` is also the answer to §12's prerequisite: rather than guessing which MCP connections
exist, run it against each real one and let it write what it finds.

### 7.1 `/onboard`, fieldnotes additions

The commonplace version assumes the only setup question is *what will you file here*. A fieldnotes
wiki has to be pointed at something, so first-run gains three steps:

1. **Ask which repos this wiki covers**, and record each as a `component` page — path or
   `org/repo`, what it is, and whether you own it, contribute to it, or merely work in it. This is
   the one legitimate exception to "seed no pages": those pages are facts, not speculation, and
   every code note's `repo:` field will point at one.
2. **Verify `drift.py` can read each of them** — `git -C <path> rev-parse origin/main` or
   `origin/master`. A repo with no remote, or an unreadable base, is a wiki whose verification
   silently does nothing. Say so at setup rather than letting it be discovered months later.
3. **Set the scope out loud.** §1 says one wiki per body of work, not per repo. Ask what the body
   of work *is*, and write the answer into `_index.md`'s opening line. It's the thing that later
   answers "does this note belong here?"

Returning mode gains one report line: **drift status per repo**, from `scripts/drift.py`. Picking a
codebase back up after three months, the first question is which notes the code has outrun.

## 8. Frontmatter delta

```yaml
repo:          # required on every note citing code — path or org/repo
sourceCommit:  # required whenever bare `file:line` refs appear
```

`repo` is per-note, not a global env var, which is what makes one-wiki-many-repos work. That change
was made for commonplace's several-personal-repos case and carries here for free.

Provenance rule unchanged in form — at least one of `sources`, `derivedFrom`, `repo` — but `repo`
is now the common case rather than the exception.

## 9. lint.py delta

**Removed:** every `raw-notes/` check, including the `raw:` existence check and the stale-queue
warning. Invariant 7 (a cited raw file cannot be deleted) goes with them.

**Added:**

- **Error:** `type: source` missing `origin`, `fetchedOn`, or `outcome`.
- **Error:** `outcome: filed` with no verbatim excerpt section — a source page that only summarizes
  has destroyed the thing §3 needs it to preserve. `nothing-new` is exempt.
- **Error:** `outcome: nothing-new` that links to no existing page — the claim "already covered"
  has to name what covers it.
- **Error:** two source pages sharing an `origin` — you read it twice; merge them, keeping the
  later `fetchedOn`.
- **Error:** `type: procedure` missing a `**Verify:**` line. No success criterion, no way to verify
  by running it.
- **Error:** bare `file:line` present but no `sourceCommit`. (The original template had this;
  commonplace dropped it.)
- **Warning:** `fetchedOn` older than 180 days — *"source read 210d ago; re-read before relying."*
- **Warning:** `component` page with no inbound links from any `mechanism` note.
- **Warning:** `procedure` whose `verifiedOn` is older than 90 days, phrased as *"last run 94d
  ago"*.

`drift.py` moves from advisory to expected: `/survey` and `/verify-against-wiki` fail loudly if a
declared repo can't be read, rather than skipping.

## 10. What not to write

A code wiki's characteristic death is auto-generated architecture documentation nobody reads. The
cold-start temptation is to point an agent at the repo and document everything; the output is a
stale, lower-fidelity restatement of code that was already readable.

**Stated explicitly in `AGENTS.md`: if a reader could get it faster by reading the code, don't
write it.**

The wiki earns its place on what the code cannot tell you:

- why something is the way it is, and what was tried before
- where the code contradicts its own documentation
- gotchas that cost someone a day
- what broke last time, and what the fix actually was
- the contracts between components that no single file states

"Start empty, don't pre-build a hub structure before you have notes to put in it" was right in the
original and gets louder here.

## 11. Sharing model

**Share the scaffold, never the content. One wiki per person. There is no team wiki.**

What gets shared is this template — `AGENTS.md`, skills, scripts, empty structure — as a repo to
clone. Each person's instance is their own, and instances never merge.

**Why, decisively:** the single-curator assumption is load-bearing across the whole pattern. There
is no merge resolution, no access control, and no concurrent-editing protocol; two people ingesting
against the same wiki produce conflicting rewrites of the same pages. That is the known weak point
of Karpathy's design, it is not cheap to fix, and the cost of duplicated notes across two personal
wikis is far lower than the cost of a merge protocol nobody maintains. This closes the open
question the previous draft left.

**Consequence for voice — this is the upside.** A wiki with exactly one reader can hold things a
team wiki cannot: your own confusion, the thing you forget every time, a blunt assessment of code
you have to work with, a note that says *I still don't understand why this works.* `AGENTS.md`
should invite that explicitly. It is some of the highest-value content in a personal work wiki and
it is precisely what gets sanitized out of a shared one.

**The wiki is its own git repo, outside the codebase it describes.** Not a secrecy rule — hygiene.
Your notes don't belong in someone else's project history, and wiki churn shouldn't show up in the
codebase's log. Where you push it is your business; no skill asks, and none adds caveats about it.

**One consequence worth protecting deliberately.** The upside above only survives while there is
exactly one reader. Publish a wiki and "I still don't understand why this works" stops getting
written — you start writing for an audience, and the most useful content is the first thing
sanitized out. If something needs to go to other people, `/writeup` generates it; the notes stay
notes.

## 12. Build order

1. Branch from `ac267ba` in this repo, or copy it to a new directory.
2. Port from commonplace, unchanged: `AGENTS.md`'s invariants and filing procedure, `_log.md`,
   `_tags.md`, `lint.py`, the type-folder layout, the templates.
3. Delete `raw-notes/` and invariant 7; apply §3's source model.
4. Apply §§1, 4–6: scoping rule, verification promotion, `component` rename, `procedure` type,
   cross-component pass.
5. Restore `/survey` from `ac267ba`, rewritten against the new filing procedure rather than
   restating it. Reshape `/ingest`, retire `/clip`, promote the two code skills.
6. Apply §9's lint changes; make `drift.py` failures loud.
7. Write §10's rule and §11's voice invitation into `AGENTS.md` prominently.
8. Lint to 0 errors, commit.

9. Run `/add-source` against each MCP connection that actually exists. Do not hand-write the
   connection list into `/ingest` — the skill probes each one with a real document and writes what
   it finds, which is the only way to learn what survives conversion.
