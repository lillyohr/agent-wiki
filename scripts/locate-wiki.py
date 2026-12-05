"""Print the root of the wiki that covers the current directory.

Inside a wiki → that wiki. Inside a code repo → every wiki with a component page whose `repo:`
matches the repo's path or its origin's org/repo. Wikis are looked for under WIKI_HOME
(default ~/Documents), one level down; folders with `-old` in their name are skipped.

Usage: python3 scripts/locate-wiki.py [dir]
Exit:  0 one wiki: its path · 3 several: their paths, then what to ask · 4 none: what to ask
"""
import os
import re
import subprocess
import sys
from pathlib import Path

WIKI_HOME = Path(os.environ.get("WIKI_HOME", "~/Documents")).expanduser()
REPO_RE = re.compile(r"^repo:\s*(.+?)\s*$", re.M)


def is_wiki(path):
    return (path / "AGENTS.md").is_file() and (path / "wiki" / "_index.md").is_file()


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
            print(path)
            return 0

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
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
