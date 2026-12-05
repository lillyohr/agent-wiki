"""Print the root of the wiki that covers the current directory.

Inside a wiki → that wiki. Inside a code repo → every registered wiki with a component page whose
`repo:` matches the repo's path or its origin's org/repo. Wikis are registered in REGISTRY, one
absolute path per line; /wiki:onboard adds them.

Usage: python3 scripts/locate-wiki.py [dir]
       python3 scripts/locate-wiki.py --register <wiki>
Exit:  0 one wiki: its path, how to work in it, and any notes · 3 several: their paths, then what
       to ask · 4 none: what to ask
"""
import json
import os
from datetime import date
import re
import subprocess
import sys
from pathlib import Path

CONFIG_HOME = Path(os.environ.get("XDG_CONFIG_HOME", "~/.config")).expanduser()
REGISTRY = CONFIG_HOME / "agent-wiki" / "wikis"
REPO_RE = re.compile(r"^repo:\s*(.+?)\s*$", re.M)
PLUGIN_ROOT = Path(__file__).resolve().parent.parent
LOG_ENTRY_RE = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\] (\w+)", re.M)
AUDIT_AFTER_OPERATIONS = 20
AUDIT_AFTER_DAYS = 14


def audit_due(root):
    """Suggest an audit once both enough work and enough time have passed since the last one."""
    try:
        entries = LOG_ENTRY_RE.findall((root / "wiki" / "_log.md").read_text())
    except OSError:
        return None
    if not entries:
        return None
    audits = [i for i, (_, op) in enumerate(entries) if op == "audit"]
    since = audits[-1] if audits else 0
    operations = len(entries) - since - (1 if audits else 0)
    days = (date.today() - date.fromisoformat(entries[since][0])).days
    if operations >= AUDIT_AFTER_OPERATIONS and days >= AUDIT_AFTER_DAYS:
        last = f"the last audit ({entries[since][0]})" if audits else f"the first log entry ({entries[0][0]})"
        return (f"Note: {operations} operations and {days} days since {last}. Suggest /wiki:audit to "
                f"the user, once per session.")
    return None


def is_wiki(path):
    return all((path / name).is_file() for name in ("AGENTS.md", "FILING.md", "wiki/_index.md"))


def registered():
    if not REGISTRY.exists():
        return []
    paths = [Path(line.strip()) for line in REGISTRY.read_text().splitlines() if line.strip()]
    return [p for p in paths if is_wiki(p)]


def register(path):
    root = Path(path).expanduser().resolve()
    if not is_wiki(root):
        print(f"{root} is not a wiki (it needs AGENTS.md, FILING.md and wiki/_index.md).")
        return 4
    current = [p.resolve() for p in registered()]
    if root not in current:
        REGISTRY.parent.mkdir(parents=True, exist_ok=True)
        REGISTRY.write_text("".join(f"{p}\n" for p in [*current, root]))
    print(f"Registered {root} in {REGISTRY}.")
    return 0


def git(cwd, *args):
    result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def org_repo(url):
    match = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", url)
    return match.group(1).lower() if match else ""


def template_version(root):
    """Every wiki is a clone of the template, so it carries the plugin manifest it was last pulled at."""
    try:
        version = json.loads((root / ".claude-plugin" / "plugin.json").read_text())["version"]
        return tuple(int(part) for part in version.split("."))
    except (OSError, ValueError, KeyError):
        return None


def report(root):
    print(root)
    print(f"Read {root}/AGENTS.md. Wiki paths in the skill (wiki/, plans/, FILING.md, _templates/) are relative to "
          f"{root}: run its scripts as `python3 {root}/scripts/<name>.py` and commit with "
          f"`git -C {root}`.")
    if root.resolve() not in [p.resolve() for p in registered()]:
        print(f"Note: this wiki isn't registered, so skills can't find it from a code repo. Offer to "
              f"run `python3 {PLUGIN_ROOT}/scripts/locate-wiki.py --register {root}`.")
    due = audit_due(root)
    if due:
        print(due)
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
              f"the user to update the wiki plugin (`claude plugin update wiki@<marketplace>`).")
    return 0


def main(argv):
    if argv[:1] == ["--register"]:
        return register(argv[1]) if len(argv) > 1 else 4

    start = Path(argv[0] if argv else ".").expanduser().resolve()
    for path in (start, *start.parents):
        if is_wiki(path):
            return report(path)

    top = git(start, "rev-parse", "--show-toplevel")
    origin = org_repo(git(start, "remote", "get-url", "origin"))
    if not top and not origin:
        print(f"{start} is not inside a wiki or a git repo. Ask the user which wiki to use.")
        return 4

    matches = []
    for root in registered():
        for page in (root / "wiki" / "components").glob("*.md"):
            found = REPO_RE.search(page.read_text())
            if not found:
                continue
            declared = re.sub(r"\s+#.*$", "", found.group(1)).strip("'\"")
            as_path = Path(declared).expanduser()
            if (top and as_path.is_absolute() and as_path.resolve() == Path(top).resolve()) \
                    or (origin and declared.lower() == origin):
                matches.append(root)
                break

    if len(matches) == 1:
        return report(matches[0])
    if matches:
        for root in matches:
            print(root)
        print("Several wikis cover this repo. Ask the user which one to use.")
        return 3
    if not registered():
        print(f"No wikis are registered in {REGISTRY}. Ask the user for the wiki's path, then run "
              f"`python3 {PLUGIN_ROOT}/scripts/locate-wiki.py --register <path>`.")
    else:
        print(f"No registered wiki has a component page for {top or origin}. Ask the user which wiki "
              f"to use; if it's one of theirs, offer to add the component page.")
    return 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
