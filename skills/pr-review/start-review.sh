#!/usr/bin/env bash
# Checks out a PR's head branch in the dedicated review worktree, pulled to
# the PR's latest state, then dumps its metadata and diff.
set -euo pipefail

REVIEWS_WORKTREE="${REVIEW_WORKTREE:-$HOME/repos/reviews}"
REPO="${REVIEW_REPO:?set REVIEW_REPO to org/repo, e.g. export REVIEW_REPO=my-org/my-repo}"

if [[ $# -ne 1 ]]; then
  echo "usage: $(basename "$0") <pr-number-or-url>" >&2
  echo "env: REVIEW_REPO=org/repo (required), REVIEW_WORKTREE=path (default ~/repos/reviews)" >&2
  exit 1
fi

PR="$1"

cd "$REVIEWS_WORKTREE"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "error: $REVIEWS_WORKTREE has uncommitted changes; commit or stash before reviewing" >&2
  exit 1
fi

# -f resets the local branch to the PR's latest state (handles force-pushes,
# equivalent to checkout + pull but also works for fork branches).
gh pr checkout "$PR" -R "$REPO" -f

echo "=== PR metadata ==="
gh pr view "$PR" -R "$REPO" \
  --json number,title,body,author,baseRefName,headRefName,headRefOid,files,additions,deletions,reviews,comments

echo
echo "=== Diff ==="
gh pr diff "$PR" -R "$REPO"

echo
echo "=== Worktree ready at $REVIEWS_WORKTREE (branch: $(git branch --show-current)) ==="
