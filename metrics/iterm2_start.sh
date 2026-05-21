#!/usr/bin/env bash
# Captures iTerm2 session state into session_metadata on SessionStart.
# No-op outside iTerm2 (ITERM_SESSION_ID unset).
. "$HOME/.klawde/common.sh"

[ -z "${ITERM_SESSION_ID:-}" ] && exit 0

INPUT=$(cat)
{ read -r SID; read -r CWD; } <<EOF
$(printf '%s' "$INPUT" | jq -r '.session_id // "", .cwd // ""' 2>/dev/null)
EOF
[ -z "$SID" ] && exit 0

TS=$(now)
sq_to SID_Q "$SID"
sq_to CWD_Q "${CWD:-.}"
sq_to TS_Q  "$TS"
sq_to ISID_Q  "$ITERM_SESSION_ID"

printf '%s' "BEGIN;
INSERT OR IGNORE INTO sessions(session_id, cwd, status, started_at, updated_at)
VALUES($SID_Q, $CWD_Q, 'running', $TS_Q, $TS_Q);
INSERT INTO session_metadata(session_id, namespace, key, value, updated_at)
VALUES($SID_Q, 'iterm2', 'session_id', $ISID_Q, $TS_Q)
ON CONFLICT(session_id, namespace, key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at;
COMMIT;" | db

exit 0