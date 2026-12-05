"""Run the scripted checks of every rule on the standards hub, in a code repo.

Each rule page linked from wiki/hubs/standards.md may have a line
    **Check:** `<command>`
naming a command that exits non-zero when the rule is broken. Each command runs in the code repo
with $WIKI set to the wiki's root, so a script kept in the wiki runs as
`python3 "$WIKI/checks/<name>.py"`. Rules whose Check line has no command (or that have no Check
line) need judgment; they are listed, not run.

Usage: python3 scripts/run-checks.py [--repo <path>]   # default: the current directory
Exit:  0 every scripted check passed · 1 a check failed or couldn't run
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
HUB = WIKI / "hubs" / "standards.md"
LINK_RE = re.compile(r"\]\((\.\./notes/[^)#\s]+\.md)\)")
CHECK_RE = re.compile(r"^\*\*Check:\*\*\s*`([^`]+)`", re.M)
TITLE_RE = re.compile(r"^title:\s*(.+)$", re.M)
TIMEOUT_SECONDS = 300
TAIL_LINES = 20


def rules():
    if not HUB.exists():
        return []
    seen, out = set(), []
    for rel in LINK_RE.findall(HUB.read_text()):
        page = (HUB.parent / rel).resolve()
        if page in seen or not page.exists():
            continue
        seen.add(page)
        text = page.read_text()
        title = TITLE_RE.search(text)
        check = CHECK_RE.search(text)
        out.append((page.stem, title.group(1).strip() if title else page.stem,
                    check.group(1).strip() if check else None))
    return out


def main(argv):
    repo = Path(argv[argv.index("--repo") + 1]).expanduser() if "--repo" in argv else Path.cwd()
    found = rules()
    if not found:
        print("No rules linked from wiki/hubs/standards.md.")
        return 0
    failed, judgment = 0, []
    for slug, title, command in found:
        if not command:
            judgment.append(f"{slug} — {title}")
            continue
        try:
            result = subprocess.run(command, shell=True, cwd=repo, capture_output=True, text=True,
                                    timeout=TIMEOUT_SECONDS, env={**os.environ, "WIKI": str(ROOT)})
            ok, output = result.returncode == 0, (result.stdout + result.stderr).strip()
        except subprocess.TimeoutExpired:
            ok, output = False, f"timed out after {TIMEOUT_SECONDS}s"
        print(f"{'PASS' if ok else 'FAIL'}  {slug} — {title}\n      $ {command}")
        if not ok:
            failed += 1
            for line in output.splitlines()[-TAIL_LINES:]:
                print(f"      | {line}")
    if judgment:
        print("\nNo scripted check (needs judgment):")
        for item in judgment:
            print(f"  {item}")
    print(f"\n{len(found) - len(judgment)} scripted, {failed} failed, {len(judgment)} need judgment")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
