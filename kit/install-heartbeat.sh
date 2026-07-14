#!/usr/bin/env bash
# Install (or reload) the hourly launchd heartbeat for The Smallest Agent (Claude Code body).
# Distinct label from the Cursor body so the two never collide.
set -euo pipefail

AGENT_DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="com.example.smallest-agent.claude-code"
PLIST_SRC="${AGENT_DIR}/${LABEL}.plist"
PLIST_DST="${HOME}/Library/LaunchAgents/${LABEL}.plist"
RUN_TICK="${AGENT_DIR}/run-tick.sh"

chmod +x "$RUN_TICK"

if [[ ! -f "$PLIST_SRC" ]]; then
  echo "Missing plist template: $PLIST_SRC" >&2
  exit 1
fi

mkdir -p "${HOME}/Library/LaunchAgents"
mkdir -p "${AGENT_DIR}/ticks/logs"

# Render absolute paths into the plist.
sed \
  -e "s|__RUN_TICK__|${RUN_TICK}|g" \
  -e "s|__AGENT_DIR__|${AGENT_DIR}|g" \
  -e "s|__LOG_DIR__|${AGENT_DIR}/ticks/logs|g" \
  "$PLIST_SRC" > "$PLIST_DST"

launchctl bootout "gui/$(id -u)/${LABEL}" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST_DST"
launchctl enable "gui/$(id -u)/${LABEL}"
launchctl kickstart -k "gui/$(id -u)/${LABEL}"

echo "Installed hourly heartbeat: ${LABEL}"
echo "  Plist: ${PLIST_DST}"
echo "  Logs:  ${AGENT_DIR}/ticks/logs/"
echo ""
echo "One manual tick now:   ${RUN_TICK}"
echo "Stop the heartbeat:    launchctl bootout gui/$(id -u)/${LABEL}"
