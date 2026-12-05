#!/bin/sh
# Start a new wiki from this template.
#
#   scripts/new-wiki.sh <name>        -> agent-wiki-<name>, next to this template
#   scripts/new-wiki.sh <path>        -> exactly that path (anything containing a /)
#
# Clones the template, names the template remote `template` (so `git pull template main`
# brings in later template fixes), registers it so skills can find it from code repos, and leaves
# it ready for /wiki:onboard.
set -eu

if [ $# -ne 1 ]; then
  echo "usage: $0 <name | path>" >&2
  exit 2
fi

template="$(cd "$(dirname "$0")/.." && pwd)"
case "$1" in
  */*) dest="$1" ;;
  *)   dest="$(dirname "$template")/agent-wiki-$1" ;;
esac

if [ -e "$dest" ]; then
  echo "error: $dest already exists" >&2
  exit 1
fi

git clone --quiet --origin template "$template" "$dest"
cd "$dest"
# template updates arrive by merge: wiki history and template history diverge by design
git config pull.rebase false
# lint runs before every commit, through pre-commit (.pre-commit-config.yaml)
if command -v pre-commit >/dev/null 2>&1; then
  pre-commit install --install-hooks >/dev/null
else
  echo "warning: pre-commit isn't installed, so commits won't be linted. Install it (brew install pre-commit)," >&2
  echo "         then run: pre-commit install" >&2
fi
python3 scripts/lint.py >/dev/null
python3 scripts/locate-wiki.py --register "$(pwd)" >/dev/null

if ! claude plugin list 2>/dev/null | grep -Eq "(^|[^[:alnum:]-])wiki@"; then
  echo "warning: the wiki plugin isn't installed. Install it with:" >&2
  echo "  claude plugin marketplace add \"$template\"" >&2
  echo "  claude plugin install wiki@agent-wiki-local" >&2
fi

echo "New wiki: $dest"
echo "Next:     cd \"$dest\" && claude, then /wiki:onboard"
