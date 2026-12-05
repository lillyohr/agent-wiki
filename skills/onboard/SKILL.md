---
name: onboard
description: Explains how to use the wiki, adds a component page per repo, and registers the wiki so skills can find it from a code repo. Run once per wiki, or when its repos change.
argument-hint: "[what changed, if re-running]"
disable-model-invocation: true
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py*), Read(//**/agent-wiki-*/AGENTS.md), Read(//**/agent-wiki-*/FILING.md), Read(//**/agent-wiki-*/wiki/**), Read(//**/agent-wiki-*/plans/**), Read(//**/agent-wiki-*/_templates/**), Bash(python3 */agent-wiki-*/scripts/lint.py*), Bash(git -C */agent-wiki-* add *), Bash(git -C */agent-wiki-* commit *), Edit(//**/agent-wiki-*/wiki/components/**), Edit(//**/agent-wiki-*/wiki/_index.md), Edit(//**/agent-wiki-*/wiki/_log.md), AskUserQuestion
---
# onboard

$ARGUMENTS

This skill is for the user, not for agents. Explain how to use the wiki, then set up its repos. Do
nothing else.

## Find the wiki

Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/locate-wiki.py` and follow what it prints. The first line
is the wiki's path. This skill calls it `<wiki>`.

If you're in a code repo and no wiki matches, ask the user which wiki the repo belongs to.

## Steps

1. **Explain the wiki** with exactly these lines, and nothing longer:

   > This wiki is where agents keep what they learn about this project, so the next session starts
   > ahead.
   >
   > - Say **"check the wiki for X"** to look something up.
   > - Say **"add this to the wiki"** or **"update the wiki with this"** to record something.
   > - Say **"check this against the wiki"** to review a change against the rules.
   > - Run **`/wiki:work <task>`** for a task that should use and update the wiki as it goes.

   If `wiki/hubs/standards.md` has no rules yet, add one line: "There are no rules yet. They come
   from your corrections, or from a style guide you hand over." Don't ask for rules now.

2. **Add the repos.** Ask which repos the wiki covers (path or `org/repo`), or whether there's no
   code yet. Make one component page per repo in `wiki/components/`, from
   `_templates/component.md`, and link each from `_index.md`. Skills use these pages to find the
   wiki from a code repo.

3. **Register the wiki** if `locate-wiki.py` said it isn't registered. Run the `--register` command
   that it printed, so that skills can find this wiki from a code repo.

4. **Log** `## [date] onboard | <what was set up or changed>`. Lint until 0 errors, and commit with
   `git -C <wiki>`.
