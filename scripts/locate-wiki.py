"""Print the root of the wiki that covers the current directory.

Inside a wiki → that wiki. Inside a code repo → every wiki with a component page whose `repo:`
matches the repo's path or its origin's org/repo. Wikis are looked for under WIKI_HOME
(default ~/Documents), one level down; folders with `-old` in their name are skipped.

Usage: python3 scripts/locate-wiki.py [dir]
Exit:  0 one wiki: its path, how to work in it, and a note when its template version differs
       3 several: their paths, then what to ask · 4 none: what to ask
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

WIKI_HOME = Path(os.environ.get("WIKI_HOME", "~/Documents")).expanduser()
REPO_RE = re.compile(r"^repo:\s*(.+?)\s*$", re.M)
PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def template_version(root):
    """Every wiki is a clone of the template, so it carries the plugin manifest it was last pulled at."""
    try:
        version = json.loads((root / ".claude-plugin" / "plugin.json").read_text())["version"]
        return tuple(int(part) for part in version.split("."))
    except (OSError, ValueError, KeyError):
        return None


def report(root):
    print(root)
    print(f"Read {root}/AGENTS.md and {root}/ABOUT.md (no ABOUT.md → suggest /wiki:onboard, and carry "
          f"on). Wiki paths in the skill (wiki/, plans/, FILING.md, _templates/) are relative to "
          f"{root}: run its scripts as `python3 {root}/scripts/<name>.py` and commit with "
          f"`git -C {root}`.")
    wiki, plugin = template_version(root), template_version(PLUGIN_ROOT)
    if root.resolve() == PLUGIN_ROOT or not wiki or not plugin or wiki == plugin:
        return 0
    show = lambda v: ".".join(map(str, v))
    if wiki < plugin:
        print(f"Note: this wiki is at template {show(wiki)}, behind the plugin's {show(plugin)}; the "
              f"skill may expect rules it doesn't have yet. Tell the user, and offer to run "
              f"`git -C {root} pull template main`.")
    else:
        print(f"Note: this wiki is at template {show(wiki)}, ahead of the plugin's {show(plugin)}. Tell "
              f"the user to run `claude plugin update wiki@agent-wiki-local`.")
    return 0


def is_wiki(path):
    return all((path / name).is_file() for name in ("AGENTS.md", "FILING.md", "wiki/_index.md"))


def git(cwd, *args):
    result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def org_repo(url):
    match = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", url)
    return match.group(1).lower() if match else ""


def main(argv):
    start = Path(argv[0] if argv else ".").expanduser().resolve()
    for path in (start, *start.parents):
        if is_wiki(path):
            return report(path)

    top = git(start, "rev-parse", "--show-toplevel")
    origin = org_repo(git(start, "remote", "get-url", "origin"))
    if not top and not origin:
        print(f"{start} is not inside a wiki or a git repo. Ask the user which wiki to use "
              f"(wikis live under {WIKI_HOME}).")
        return 4

    matches = []
    for root in sorted(WIKI_HOME.iterdir()):
        if not root.is_dir() or "-old" in root.name or not is_wiki(root):
            continue
        for page in (root / "wiki" / "components").glob("*.md"):
            found = REPO_RE.search(page.read_text())
            if not found:
                continue
            declared = found.group(1).strip("'\"")
            as_path = Path(declared).expanduser()
            if (top and as_path.is_absolute() and as_path.resolve() == Path(top).resolve()) \
                    or (origin and declared.lower() == origin):
                matches.append(root)
                break

    if len(matches) == 1:
        return report(matches[0])
    for root in matches:
        print(root)
    if len(matches) > 1:
        print("Several wikis cover this repo. Ask the user which one to use.")
        return 3
    if not matches:
        print(f"No wiki has a component page for {top or origin}. Ask the user which wiki to use "
              f"(wikis live under {WIKI_HOME}); if it's one of theirs, offer to add the component "
              f"page.")
        return 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
