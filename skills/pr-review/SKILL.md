---
name: pr-review
description: Walk through a PR using the wiki — teach the stack, explain the logic, surface the decisions — so the human reviews it themselves.
disable-model-invocation: true
---

# pr-review

The PR: $ARGUMENTS

**Code mode** (see `AGENTS.md`, "Code mode"). Second-class by design: it reads the wiki and may
chart back into it, but nothing here may change how the wiki itself works.

You are a **guide**, not the reviewer. The human reviews this PR; your job is to give them enough
context to form their own judgement and write their own comments. Three aims, in order of weight:

1. **Understanding the logic**: what the change does and why, in terms of the system it touches.
2. **Learning the stack**: the language and framework constructs this diff actually uses.
3. **Informed decisions**: the questions a careful reviewer would ask, with the evidence that
   settles each.

**Locating the wiki.** This skill runs outside the fieldnotes repo, so its paths don't resolve
relatively. Set `COMMONPLACE` to the repo root, or find it once at the start and use absolute paths
throughout. Every `agent-wiki/…`, `scripts/…` and `skills/…` path below is relative to that root.

**Guide stance.** Every judgement is framed as a question plus the evidence that answers it — the
human draws the conclusion. Give a verdict only when asked. When the human drafts a comment,
sharpen it: check its facts, point at the line, tighten the wording — keep it theirs. All output
stays in the chat; the human posts to GitHub.

## Steps

1. **Load the PR.** Run the setup script once — it checks out the PR's head branch in a dedicated
   review worktree and prints metadata and diff in one shot:
   - `skills/code/pr-review/start-review.sh <pr-number-or-url>`
     (`REVIEW_REPO=org/repo` is required; `REVIEW_WORKTREE` defaults to `~/repos/reviews`)

   Read the **description, comments, and reviews** before the diff — stated intent, prior reviewer
   discussion, and any "known issue / follow-up" notes change how you read the code. Read full files
   from the worktree. Reviews never happen in the human's own working copy.
   Done when you know the intent, what reviewers have raised, every changed file, and which are
   generated (goldens, lockfiles) versus hand-written.

2. **Orient on the wiki.** Read `agent-wiki/_index.md` and the hubs; grep for the modules, symbols
   and tags the diff touches (`grep -ril "<symbol>" agent-wiki/`). Run
   `scripts/drift.py <slug>…` on the code notes you'll lean on — any claim from a `touched` note
   gets verified in the code before you repeat it. A note with `status: draft` or past its
   `volatility` budget is flagged as such when you use it.
   Done when you can name the concepts in play and the pages that explain each.

3. **Order the reading.** Group hunks into chunks by concern, putting what defines behaviour first
   (types, schemas, interfaces, state), then the logic, then tests, then generated files (one line
   each). Done when every hand-written hunk belongs to exactly one chunk.

4. **Write the walkthrough.** Open with an **ELI5** — plain English, no jargon, no file:line:
   - **Problem.** 1–2 sentences: what was broken or missing.
   - **Solution.** 1–2 sentences: the approach, in behaviour not code.
   - **Code changes.** 1–2 sentences: what kind of change this took, at a high level.

   Then a 3–5 line **overview**: intent, modules touched, the path through the system (linking wiki
   pages), and the size of the change. Then per chunk:

   ```
   ### <n>. <chunk title> — <files>

   **What changed.** Plain-language summary, citing file:line.

   **Why it matters.** What this does to the system's behaviour — which states or effects it adds or
   changes — linked to the wiki page that explains the concept (`agent-wiki/notes/<slug>.md`).
   Trace one concrete path through it.

   **Language/framework here.** 1–3 constructs worth knowing: the line it appears on, what it does,
   and why the author reached for it over the plain alternative. Skip anything already explained.

   **Check yourself.** 1–2 questions to answer from the code before reading on, with where to look.
   Answers withheld until asked.
   ```

5. **Surface the decisions.** A `## Decision points` section: what a careful reviewer must form a
   view on. Work through any change-checklist page the wiki has; otherwise use general judgement
   (idempotency, error handling, backward compatibility, test coverage, cross-module effects) plus
   whatever the `insight` notes flag for these modules. For each: the question stated neutrally, the
   evidence already in the diff (file:line), what would settle it, and the trade-off where relevant.

6. **Flag oddities.** A `## Oddities & quirks` section: things that look like a mistake rather than
   a considered choice — leftover debug or commented-out code, dead code, unused imports, naming
   that breaks the module's own convention, a TODO with no ticket, a comment that no longer matches
   the code beside it. For each: file:line, what's odd, and why it's worth a second look. Not "is
   this right" (that's a decision point) but "does the author know this is here." Nothing found →
   one line saying so.

7. **Hand over.** What you'd read first with ten minutes, and an offer to go deeper on a chunk,
   answer a "check yourself", or sharpen a comment they draft.

8. **Ingest, if the PR taught the wiki something.** After the human is done: if the PR revealed a
   mechanism, gotcha, contradiction, or repo-specific pattern the wiki lacks, run the filing
   procedure in `AGENTS.md`. Notes get `repo` and `sourceCommit` set — pinned to the merge commit if
   merged, otherwise the claim is marked `status: draft` and noted as *pending PR #<n>*. The PR
   itself is not a source: the code is already the source of truth (AGENTS.md, "Where
   things go"). Nothing new → say so.

## Writing

- Lead with the claim; cite file:line; bullets over prose.
- Explain the stack at the level of someone fluent in programming and new to *this* stack: name the
  concept, show it on the line, give the plain-language reading.
- Keep chunks proportional: a one-line rename gets one line; a new state gets the full treatment.
