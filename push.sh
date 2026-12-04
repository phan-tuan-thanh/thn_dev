#!/usr/bin/env bash
set -euo pipefail

# Chuyển về thư mục gốc của repo
REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

BRANCH="$(git symbolic-ref --short HEAD 2>/dev/null || git rev-parse --abbrev-ref HEAD)"
COMMIT_MSG="${1:-Update $(date '+%Y-%m-%d %H:%M:%S')}"

# Kiểm tra thay đổi chưa commit
if [[ -n "$(git status --porcelain)" ]]; then
  echo "→ Đang stage toàn bộ thay đổi..."
  git add -A

  echo "→ Đang commit với nội dung: $COMMIT_MSG"
  git commit -m "$COMMIT_MSG"
else
  echo "→ Không có thay đổi mới để commit."
fi

# Kiểm tra xem nhánh hiện tại có commit chưa push hoặc chưa có upstream không
if ! git rev-parse --abbrev-ref --symbolic-full-name '@{u}' >/dev/null 2>&1; then
  echo "→ Đang push lần đầu lên origin/$BRANCH..."
  git push -u origin "$BRANCH"
elif [[ "$(git rev-list --count '@{u}..HEAD')" -gt 0 ]]; then
  echo "→ Đang push lên origin/$BRANCH..."
  git push origin "$BRANCH"
else
  echo "✓ Nhánh $BRANCH đã đồng bộ với origin/$BRANCH."
fi
