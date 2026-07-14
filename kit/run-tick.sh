#!/usr/bin/env bash
# Run one hourly tick for The Smallest Agent (Claude Code body).
# Headless via `claude -p` so it runs unattended, with no app open.
set -euo pipefail

AGENT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$AGENT_DIR"

# Durable auth for unattended runs. A long-lived token (`claude setup-token`)
# lives in the login Keychain, not in this file or the plist. Read it into the
# env so headless ticks don't stall on an expired interactive session token.
# If the Keychain item isn't present yet, fall back to the CLI's own login.
_TOKEN="$(security find-generic-password -s "smallest-agent-oauth" -w 2>/dev/null || true)"
if [[ -n "${_TOKEN:-}" ]]; then
  export CLAUDE_CODE_OAUTH_TOKEN="$_TOKEN"
  _AUTH_STATUS="keychain long-lived token"
else
  _AUTH_STATUS="CLI login fallback (no keychain token found)"
fi
unset _TOKEN

mkdir -p ticks/logs

STAMP="$(date -u +"%Y-%m-%dT%H%M%SZ")"
LOG="ticks/logs/${STAMP}.log"

# Battery guard: on battery below the floor, skip the tick to protect the
# user's charge. Being small means not draining someone to look busy.
# Override the floor with SMALLEST_AGENT_BATTERY_FLOOR (percent); 0 disables.
FLOOR="${SMALLEST_AGENT_BATTERY_FLOOR:-30}"
if command -v pmset >/dev/null 2>&1 && [[ "$FLOOR" -gt 0 ]]; then
  BATT="$(pmset -g batt 2>/dev/null)"
  if grep -q "Battery Power" <<<"$BATT"; then
    PCT="$(grep -oE '[0-9]+%' <<<"$BATT" | head -1 | tr -d '%')"
    if [[ -n "${PCT:-}" && "$PCT" -lt "$FLOOR" ]]; then
      echo "=== tick ${STAMP} — skipped: on battery at ${PCT}% (< ${FLOOR}% floor) ===" >> "$LOG"
      exit 0
    fi
  fi
fi

BOOTSTRAP="$(cat bootstrap.md)"

{
  echo "=== tick ${STAMP} ==="
  echo "cwd: ${AGENT_DIR}"
  echo "body model: ${SMALLEST_AGENT_MODEL:-claude-sonnet-5} (spawns opus/haiku subagents per AGENTS.md)"
  echo "permission: ${SMALLEST_AGENT_PERMISSION:-acceptEdits}"
  echo "auth: ${_AUTH_STATUS:-unknown}"
  echo "---"
} >> "$LOG"

if ! command -v claude >/dev/null 2>&1; then
  echo "ERROR: claude CLI not found on PATH" | tee -a "$LOG"
  exit 127
fi

# The body runs on Sonnet; the tick spawns Opus (plan) and Haiku (chore)
# subagents from inside, following AGENTS.md's three-mind routing.
claude -p \
  --model "${SMALLEST_AGENT_MODEL:-claude-sonnet-5}" \
  --permission-mode "${SMALLEST_AGENT_PERMISSION:-acceptEdits}" \
  --setting-sources project,local \
  --append-system-prompt "$(cat AGENTS.md)" \
  "$BOOTSTRAP" \
  2>&1 | tee -a "$LOG"

echo "=== end ${STAMP} ===" >> "$LOG"
