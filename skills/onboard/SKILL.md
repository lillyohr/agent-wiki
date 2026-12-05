---
name: onboard
description: Set up a freshly cloned wiki, or orient someone who's returning to one. Run this first if you don't know what this repo is.
disable-model-invocation: true
---

# onboard

Focus, if given: $ARGUMENTS

Two jobs, and which one you're doing is determined by what's already here:

- **Empty wiki** — someone has just cloned this and has no idea what it is or what to do. Set it
  up, explain the model, and leave them with one concrete next action.
- **Populated wiki** — someone is returning, possibly after months. Tell them what's in it, what's
  gone stale, and what's worth doing next.

Detect by counting real pages: `ls wiki/notes wiki/components
wiki/hubs`. Only the three `_`-prefixed meta files and `.gitkeep`s → first run.

**Output is chat-only in returning mode.** First-run mode writes, but only the things listed in
step 9, and each is confirmed first.

---

## First run

The reader knows nothing. Assume no context: not what this wiki is for, not what the
folders mean, not that skills need installing.

1. **Say what this is, in four lines.** A private wiki about a software project, from planning through code, written by agents and
   read by them. Work gets done, what it taught gets filed as atomic linked pages, and the agent
   does the cross-referencing and verification that makes people abandon wikis. Don't lecture —
   four lines, then move.

2. **Check the environment.** `python3 scripts/lint.py` runs clean; `git status` works; `git log`
   has at least one commit. Anything broken → fix or report it before continuing, since every other
   step assumes these work.

3. **Check the skills are installed.** They ship as the `wiki` plugin, installed once for
   every wiki from the template and invoked namespaced (`/wiki:work`). Check `claude plugin list`
   for `wiki@agent-wiki-local`. Missing → show these commands and ask before running them:
   ```sh
   claude plugin marketplace add "$HOME/Documents/agent-wiki"
   claude plugin install wiki@agent-wiki-local
   ```
   Never symlink `skills/*` into `~/.claude/skills/`: commonplace ships skills with the same names,
   and a duplicate name silently shadows one of them.

4. **Explain the loop, concretely.** Not the full schema — `AGENTS.md` is there for that, and they
   don't need it yet. Just:
   - `/work <task>` does the work and files what it taught. `/ingest <doc>` reads a document
     into pages. `/ask` queries them. There is no raw layer — the code and the systems that own
     the docs are the sources.
   - The agent writes everything. `AGENTS.md` changes only when they agree to the specific change.
   - Nothing enters the wiki unless they ask for it. That rule is what keeps it from becoming a
     dump, and it only works if they believe it.

5. **Ask which repos this wiki covers.** Path or `org/repo` for each, and for each one: what it is,
   and whether they own it, contribute to it, or merely work in it. No code yet (planning) → say
   that verification will run against their recorded decisions until code exists, skip step 6, and
   add the repo's component page when the first repo is created.

6. **Check `drift.py` can actually read them.** For each repo:
   `git -C <path> rev-parse origin/main` (or `origin/master`). A repo with no remote, or an
   unreadable base, means verification silently does nothing — and a wiki whose verification
   silently does nothing is worse than one with none. Say so now, loudly, rather than letting it be
   discovered in six months. `scripts/drift.py` exits 2 on this for the same reason.

7. **Set the scope out loud.** One wiki per body of work, not per repo. Ask what the body of work
   *is* — the area they keep coming back to, not the current ticket — and write the answer into
   `_index.md`'s opening line. That sentence is what later answers "does this page belong here?"

8. **Ask what they'll be working on.** Two or three areas, concretely. This seeds the tag
   vocabulary, and getting it wrong means fighting it later. Don't guess, don't offer a default
   list, and don't accept "everything".

9. **Set up, confirming each write:**
   - `wiki/_tags.md` — register their domains under `## Domains`, one line each with a short
     gloss. Note obvious rejected aliases (`auth`, not `authn`/`auth-service`). Lint errors on
     unregistered tags, so this is what unblocks their first filing pass.
   - `wiki/components/<repo>.md` — one page per repo from step 5. **This is the one
     legitimate exception to "seed no pages":** these are facts, not speculation, and every code
     page's `repo:` field will point at one.
   - `wiki/_index.md` — the scope line from step 7.
   - `wiki/_log.md` — an `onboard` entry.
   - **No hubs, no notes, no placeholder pages.** Hubs are created when a topic gets its second
     page. Pre-building structure before there is anything to put in it is the classic way these
     wikis rot, and the schema says so for a reason.

10. **Check for connected sources.** List the MCP servers available. Any that could supply
   documents — Notion, Confluence, Drive, Gmail — get named, so `/ingest` knows what it can reach.
   None → say so; `/ingest` handles URLs and pasted text without any of them.

11. **Give them one next action**, not a menu. Almost always: run `/work` on the next real
   task they have in this codebase, and watch what gets filed. One task end to end teaches more
   than reading the schema.

12. **Offer `AGENTS.md`** for when they want the rules, and say plainly that it is the one file they
   can edit — it is how they change the agent's behaviour.

---

## Returning

They know what this is. They've forgotten what's in it.

1. **Read** `wiki/_index.md`, `_tags.md`, and the last ~15 `_log.md` entries
   (`grep "^## \[" wiki/_log.md | tail -15`). Run `scripts/lint.py`.

2. **Report, in this order:**
   - **Shape** — how many pages, across which domains, and which hubs exist. Per hub, one line:
     roughly how many pages hang off it, and when it was last touched.
   - **Where it's thin** — a domain tag with one or two pages, or a hub with no recent activity.
     Not a criticism; it's where the wiki isn't yet load-bearing.
   - **What's in flight** — open task files (`grep -l "^status: open" tasks/*.md`), stubs and
     `status: draft` pages, and anything lint flags as
     past its `volatility` budget.
   - **Drift** — `scripts/drift.py` per repo. Picking a codebase back up, the first question is
     which pages the code has outrun.
   - **Last session** — what the final few log entries did, and what they were `Wanted:` for.

3. **Suggest one to three next actions**, each with why now. Prefer finishing what's in flight over
   starting something: an open task that's gone quiet, a stub worth filling, a draft that could be settled, a queued
   page the code has drifted past. Point at `/audit` if the real answer is "this needs a health check"
   rather than any single action.

4. **Scoped by `$ARGUMENTS`** → restrict all of the above to that tag or hub and say so.

---

## Rules

- **Assume nothing in first-run mode.** The reader may not know what a wiki is for, what `/ingest`
  does, or that skills need symlinking. This is the one skill written for someone with zero context.
- **Ask before writing, and before touching `~/.claude/skills/`.** That is outside the repo.
- **Seed almost nothing.** Tags are vocabulary and the scope line is a fact, so both are fine.
  Component pages for the repos this wiki covers are the one page-level exception — they're facts
  too, and every code page points at one. Hubs, notes, placeholders: no. An empty wiki is correct.
- **Don't recite `AGENTS.md`.** Point at it. Four lines of model beats forty of schema, and they'll
  read the schema when they need it.
- Returning mode writes nothing.
