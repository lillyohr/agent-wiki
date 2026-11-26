#!/bin/sh
# Start a new fieldnotes wiki from this template.
#
#   scripts/new-wiki.sh <name>        -> ~/Documents/fieldnotes-<name>
#   scripts/new-wiki.sh <path>        -> exactly that path (anything containing a /)
#
# Clones the template, names the template remote `template` (so `git pull template main`
# brings in later template fixes), and leaves the new wiki ready for /fieldnotes:onboard.
set -eu

if [ $# -ne 1 ]; then
  echo "usage: $0 <name | path>" >&2
  exit 2
fi

template="$(cd "$(dirname "$0")/.." && pwd)"
case "$1" in
  */*) dest="$1" ;;
  *)   dest="$HOME/Documents/fieldnotes-$1" ;;
esac

if [ -e "$dest" ]; then
  echo "error: $dest already exists" >&2
  exit 1
fi

git clone --quiet --origin template "$template" "$dest"
cd "$dest"
# template updates arrive by merge: wiki history and template history diverge by design
git config pull.rebase false
python3 scripts/lint.py >/dev/null

echo "New wiki: $dest"
echo "Next:     cd \"$dest\" && claude, then run /fieldnotes:onboard"
