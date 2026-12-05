# agent-wiki — agent conventions

This wiki records what agents learn while they work on a software project, from planning to code.
The next session starts with that knowledge. In this file and in `FILING.md`, **the wiki** is this
whole repo, **pages** are the files in `wiki/`, and **notes** are the pages in `wiki/notes/`.

**Read `ABOUT.md` first.** It says who the user is, what the wiki covers, and which repos it spans.
If there's no `ABOUT.md`, suggest that the user run `/wiki:onboard`. Don't create it yourself.

**Read `FILING.md` before you write or change anything.** It has the rules and steps for writing.

Edit this file or `ABOUT.md` only after the user agrees to the specific change.

`skills/` and `.claude-plugin/` are the source of the wiki plugin. In a wiki, ignore them: the
installed plugin is what runs.

## Where to find what

```
ABOUT.md       who the user is, what the wiki covers, its repos
FILING.md      how to write and file pages
wiki/          _index.md (components, hubs, stubs), _log.md, _tags.md, components/, notes/, hubs/
plans/         plans, specs and work in progress, one dated file each
user-docs/     documents for a person, written by /wiki:writeup; never cited from wiki/
scripts/       lint.py (runs on every commit), drift.py (finds pages whose code changed), locate-wiki.py
_templates/    page shapes; examples/ has a finished note and component page
```

**Page types:**
- `note`: any claim, such as how something works, a gotcha, a decision, a wrong hypothesis, or a
  lookup table. Lives in `notes/`.
- `procedure`: how to do something. Lives in `notes/`.
- `component`: a service, module, dependency or team, with one page per repo the wiki spans. Lives
  in `components/`.
- `hub`: a list of links into one topic. Lives in `hubs/`.

Each page holds one idea and belongs to a concept, never to a ticket. `wiki/hubs/standards.md` lists
the rules that every change must follow. `/wiki:check` checks changes against exactly that list.

**How the user refers to the wiki.** "The wiki" means this wiki. "The testing doc" or "the Haskell
notes" means that topic's hub. "Check the wiki for X" asks for a lookup (`/wiki:ask`). "Check this
against the wiki" asks for a review of a change (`/wiki:check`).

## Looking things up

Each filename states the page's claim. If the claim is about one subsystem, the filename starts with
that subsystem's name. Run `ls wiki/notes/` and choose pages by name. Then use:

- `_index.md` and the hubs, and follow their links
- `grep -rlE "^tags:.*[[ ,]<tag>[],]" wiki/` to search by tag, `grep -ril "<term>" wiki/` by keyword
- `grep -rl "](.*/<slug>.md)" wiki/` to find backlinks (they aren't stored in frontmatter)
- `grep "^## \[[0-9]" wiki/_log.md | tail -5` to see recent work
- `grep -rl "^status: open" plans/` to see work in progress

## How far to trust what you read

- **The code as it is now is right.** Code changes after a page is written, so any page can go out
  of date. If a page disagrees with the current code, the code is right and the page is wrong.
  Before the code exists, the user's recorded decision or the cited document is right.
- **A page with no `repo`** records a decision or what a document says. Nobody has checked it
  against code.
- **`status: draft`** means nobody has verified the page. **`status: stub`** marks a placeholder: a
  question with no answer yet. Don't cite a stub.
- **Plans go out of date fast.** A plan records what someone meant to do on one day, not what is
  true. Before you act on a claim in a plan, check it against the current code or its source.
- **A lint warning that a page is old** means: check the page before you rely on it.

## Verification

Check a claim when you're about to rely on it, not on a schedule. drift compares pages with your
local copy of the code repo's remote, so run `git -C <repo> fetch` first.

- For a claim about code, run `python3 scripts/drift.py <slug>…` before you act on it:
  - `fresh` (the file hasn't changed) or `moved` (the file changed, but not the cited lines): rely
    on the claim.
  - `touched` or `symbol-gone` (the cited code changed): read the current code. If the claim still
    holds, update the cited commit and lines and set `verifiedOn` to today. If it doesn't, rewrite
    the page.
- Before you start work in an area, run `python3 scripts/drift.py` with no arguments. It checks
  every page.
- drift can't check a claim that cites no lines, or a decision with no code yet. Check those
  against the code, the document, or the user yourself.
