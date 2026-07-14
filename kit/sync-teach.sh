#!/usr/bin/env bash
# One-way sync of teach/*.md into a separate public repo checkout.
#
# Why this shape: the monorepo this agent lives in also holds private
# material you would not want public. This script copies file bytes only —
# never git history, never commit messages — into a target repo that has no
# shared git objects with the monorepo. If this script's safety ever depends on anything
# other than "it only reads teach/*.md and only writes bytes," that is a
# regression.
#
# Usage: ./sync-teach.sh <path-to-public-repo-checkout>
set -euo pipefail

AGENT_DIR="$(cd "$(dirname "$0")" && pwd)"
SOURCE_DIR="$AGENT_DIR/teach"

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <path-to-public-repo-checkout>" >&2
  exit 1
fi

TARGET_DIR="$1"

if [[ ! -d "$TARGET_DIR/.git" ]]; then
  echo "Error: $TARGET_DIR is not a git repo checkout. Refusing to sync." >&2
  echo "(This script only writes into an existing, separate repo — it never creates or initializes one.)" >&2
  exit 1
fi

if [[ "$(cd "$TARGET_DIR" && git rev-parse --show-toplevel)" == "$(cd "$AGENT_DIR" && git rev-parse --show-toplevel 2>/dev/null || echo __not_a_repo__)" ]]; then
  echo "Error: target repo resolves to the same git toplevel as this monorepo. Refusing to sync." >&2
  exit 1
fi

echo "Source: $SOURCE_DIR"
echo "Target: $TARGET_DIR"
echo
echo "--- dry run (no files touched) ---"
rsync -av --dry-run --delete --include='*.md' --exclude='*' "$SOURCE_DIR/" "$TARGET_DIR/"
echo "--- end dry run ---"
echo

read -r -p "Apply the above? Only .md file bytes are copied — no git history, no monorepo commit messages. [y/N] " REPLY
if [[ ! "$REPLY" =~ ^[Yy]$ ]]; then
  echo "Aborted. Nothing was written."
  exit 0
fi

rsync -av --delete --include='*.md' --exclude='*' "$SOURCE_DIR/" "$TARGET_DIR/"

pushd "$TARGET_DIR" >/dev/null
if git diff --quiet && git diff --cached --quiet && [[ -z "$(git status --porcelain)" ]]; then
  echo "No changes to commit — target repo already matches teach/."
  popd >/dev/null
  exit 0
fi

git add -A
# Freshly authored here, never copied from the monorepo's own commit log.
git commit -m "sync teach/ content ($(date -u +%Y-%m-%d))"
popd >/dev/null

echo
echo "Synced and committed in $TARGET_DIR. Nothing pushed — push is a separate, sponsor-reviewed act."
