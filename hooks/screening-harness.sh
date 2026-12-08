#!/bin/sh
# Native hook dispatcher for the shared screening adapter. Bootstrap links the skill into both agent homes.
# A machine without the skill must stay unaffected: a missing adapter exits 0 instead of failing every shell call.
adapter="$HOME/.agents/skills/fde-screening/scripts/screening.py"
[ -f "$adapter" ] || adapter="$HOME/.claude/skills/fde-screening/scripts/screening.py"
[ -f "$adapter" ] || exit 0
exec python3 "$adapter" --hook
