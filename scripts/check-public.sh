#!/usr/bin/env bash
# Fails if the tree holds something that should not reach a public repository.
# Personal terms live in the untracked .context/private-terms.txt, one regex per line,
# because a committed list of them would publish exactly what it is meant to catch.
#
#   check-public.sh              the staged index: what the next commit would publish (pre-commit hook)
#   check-public.sh --worktree   the working tree, tracked and untracked files alike, minus .gitignore:
#                                what `git add -A` would publish, for checking work before staging it
set -u
cd "$(git rev-parse --show-toplevel)" || exit 2
status=0

case "${1:-}" in
  "") scope=(--cached); listing=(--cached); where="tracked" ;;
  --worktree) scope=(--untracked); listing=(--cached --others --exclude-standard); where="working-tree" ;;
  *) echo "usage: $0 [--worktree]" >&2; exit 2 ;;
esac

report() {
  echo "check-public: $1" >&2
  status=1
}

email=$(git config user.email)
case "$email" in
  *@users.noreply.github.com) ;;
  *) report "git user.email is not a GitHub noreply address, so commits would publish it" ;;
esac

# /home/ counts only at the start of a path, because web URLs often contain it mid-path.
generic='/Users/|(^|[[:space:]"'"'"'`(=])/home/[a-z]|~/Documents|~/\.claude'
if hits=$(git grep "${scope[@]}" -nIE "$generic" -- . ':!scripts/check-public.sh' ':!CLAUDE.md'); then
  report "local paths in $where files:"
  echo "$hits" | cut -c1-160 >&2
fi

if tracked=$(git ls-files "${listing[@]}" | grep -E '(^|/)(\.context/|CLAUDE\.local\.md|\.DS_Store|__pycache__/|settings\.local\.json|\.pyc$)'); then
  report "private or machine-local files would be published ($where):"
  echo "$tracked" >&2
fi

terms=.context/private-terms.txt
if [ -f "$terms" ]; then
  if hits=$(git grep "${scope[@]}" -nIiE -f "$terms" -- .); then
    report "private terms in $where files:"
    echo "$hits" | cut -c1-160 >&2
  fi
else
  echo "check-public: no $terms, so only generic checks ran" >&2
fi

[ "$status" -eq 0 ] && echo "check-public: clean ($where)"
exit "$status"
