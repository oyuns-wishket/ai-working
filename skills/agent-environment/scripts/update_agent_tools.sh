#!/bin/bash
# Keep Claude Code, Codex CLI, the Paseo CLI/daemon and the Paseo desktop app current.
#
# Why this exists: Paseo's Claude model picker is a manifest compiled into the Paseo server
# package, and the Codex model list comes from the installed Codex CLI. A new model therefore
# appears only after the Paseo CLI (daemon) and the backends are upgraded AND the daemon restarts.
# None of those happen on their own when the daemon runs under its own LaunchAgent:
#   - npm-global CLIs (Paseo CLI, Codex) have no auto-updater;
#   - native Claude Code only self-updates from interactive sessions, not from the
#     stream-json sessions Paseo spawns;
#   - the desktop app stages updates but installs them only on quit, and a host app that is
#     never quit keeps the staged update forever;
#   - a running daemon keeps its old manifest until restarted.
#
# Safety: each tool is upgraded only when a newer version exists. The daemon restart (which
# ends every live agent process) waits until no agent is running; idle agents resume from
# Paseo's persisted sessions. The desktop app is replaced only after a sha512 + code-signature
# check, and only when the app is closed or the console has been idle.
#
# Usage:
#   update_agent_tools.sh                     check and update everything (default)
#   update_agent_tools.sh --dry-run           report what would change
#   update_agent_tools.sh --no-restart        update but never restart the daemon
#   update_agent_tools.sh --app-now           replace an open desktop app without waiting for console idle
#   update_agent_tools.sh --install-launchagent [--interval SECONDS]
#   update_agent_tools.sh --uninstall-launchagent
set -u

LABEL="com.ai-working.agent-tools-update"
DAEMON_LABEL="com.getpaseo.daemon"
APP_PATH="/Applications/Paseo.app"
APP_BUNDLE_ID="sh.paseo.desktop"
APP_FEED="https://github.com/getpaseo/paseo/releases/latest/download/latest-mac.yml"
APP_IDLE_MIN_SECONDS=900
RESTART_WAIT_SECONDS=1500

STATE_DIR="$HOME/.local/state/ai-working"
LOG_FILE="$STATE_DIR/agent-tools-update.log"
PENDING_FILE="$STATE_DIR/agent-tools-update.restart-pending"
LOCK_DIR="$STATE_DIR/agent-tools-update.lock"

export PATH="$HOME/.local/bin:/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"

DRY_RUN=0
NO_RESTART=0
APP_NOW=0
INTERVAL=3600

log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"; }

# version_gt A B: true when A is strictly newer than B.
version_gt() {
  [ -n "$1" ] && [ -n "$2" ] && [ "$1" != "$2" ] &&
    [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$1" ]
}

npm_global_version() {
  npm ls -g --depth=0 --json "$1" 2>/dev/null |
    python3 -c 'import json,sys
try: print(json.load(sys.stdin)["dependencies"][sys.argv[1]]["version"])
except Exception: pass' "$1"
}

npm_latest_version() { npm view "$1" version 2>/dev/null; }

mark_restart() {
  [ "$DRY_RUN" = 1 ] && return
  mkdir -p "$STATE_DIR"
  printf '%s\n' "$1" >>"$PENDING_FILE"
}

update_npm_cli() { # package display-name
  local pkg="$1" name="$2" cur latest
  cur=$(npm_global_version "$pkg")
  if [ -z "$cur" ]; then
    log "$name: not installed through npm -g, skipped"
    return
  fi
  latest=$(npm_latest_version "$pkg")
  if ! version_gt "$latest" "$cur"; then
    log "$name: $cur is current"
    return
  fi
  if [ "$DRY_RUN" = 1 ]; then
    log "$name: would update $cur -> $latest"
    return
  fi
  if npm install -g "$pkg@$latest" >/dev/null 2>&1; then
    log "$name: updated $cur -> $(npm_global_version "$pkg")"
    mark_restart "$name $cur->$latest"
  else
    log "$name: update to $latest FAILED"
  fi
}

update_claude_code() {
  local bin cur after
  bin=$(command -v claude 2>/dev/null)
  if [ -z "$bin" ]; then
    log "Claude Code: not installed, skipped"
    return
  fi
  cur=$("$bin" --version 2>/dev/null | awk '{print $1}')
  if [ "$DRY_RUN" = 1 ]; then
    log "Claude Code: $cur installed, latest on npm $(npm_latest_version @anthropic-ai/claude-code)"
    return
  fi
  "$bin" update >/dev/null 2>&1
  after=$("$bin" --version 2>/dev/null | awk '{print $1}')
  if [ "$after" != "$cur" ]; then
    log "Claude Code: updated $cur -> $after"
    mark_restart "Claude Code $cur->$after"
  else
    log "Claude Code: $cur is current"
  fi
}

console_idle_seconds() {
  ioreg -c IOHIDSystem 2>/dev/null | awk '/HIDIdleTime/ {print int($NF/1000000000); exit}'
}

app_running() { pgrep -f "$APP_PATH/Contents/MacOS/Paseo" >/dev/null 2>&1; }

app_manages_daemon() {
  python3 - "$HOME/Library/Application Support/Paseo/desktop-settings.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
    print("yes" if d.get("settings", {}).get("daemon", {}).get("manageBuiltInDaemon") else "no")
except Exception:
    print("no")
PY
}

running_agent_count() {
  paseo ls -g --background --json 2>/dev/null |
    python3 -c 'import json,sys
try: print(sum(1 for a in json.load(sys.stdin) if a.get("status")=="running"))
except Exception: print(-1)'
}

update_paseo_app() {
  [ -d "$APP_PATH" ] || { log "Paseo app: not installed, skipped"; return; }
  local cur arch feed latest zip sha rollout reldate tmp got team_old team_new was_running idle
  cur=$(defaults read "$APP_PATH/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)
  case "$(uname -m)" in arm64) arch=arm64 ;; *) arch=x64 ;; esac
  feed=$(curl -fsSL --max-time 30 "$APP_FEED" 2>/dev/null) || { log "Paseo app: release feed unreachable"; return; }
  latest=$(printf '%s\n' "$feed" | awk '/^version:/ {print $2; exit}')
  if ! version_gt "$latest" "$cur"; then
    log "Paseo app: $cur is current"
    return
  fi
  zip="Paseo-$latest-$arch.zip"
  sha=$(printf '%s\n' "$feed" | awk -v z="$zip" '$0 ~ "url: "z"$" {f=1; next} f && /sha512:/ {print $2; exit}')
  rollout=$(printf '%s\n' "$feed" | awk '/^rolloutHours:/ {print $2; exit}')
  reldate=$(printf '%s\n' "$feed" | awk -F"'" '/^releaseDate:/ {print $2; exit}')
  if [ -z "$sha" ]; then
    log "Paseo app: no checksum for $zip in feed, skipped"
    return
  fi
  # Respect the publisher's staged rollout window before taking a fresh release.
  if [ -n "$rollout" ] && [ -n "$reldate" ]; then
    local rel_epoch
    rel_epoch=$(date -j -u -f '%Y-%m-%dT%H:%M:%S' "${reldate%%.*}" +%s 2>/dev/null || echo 0)
    if [ $(( $(date +%s) - rel_epoch )) -lt $(( rollout * 3600 )) ]; then
      log "Paseo app: $latest still inside its ${rollout}h rollout window, will retry"
      return
    fi
  fi
  was_running=0
  if app_running; then
    was_running=1
    if [ "$(app_manages_daemon)" = yes ] && [ "$(running_agent_count)" != 0 ]; then
      log "Paseo app: $cur -> $latest pending (app owns the daemon and agents are running)"
      return
    fi
    idle=$(console_idle_seconds)
    if [ "$APP_NOW" = 0 ] && [ "${idle:-0}" -lt "$APP_IDLE_MIN_SECONDS" ]; then
      log "Paseo app: $cur -> $latest pending (console in use, idle ${idle:-0}s)"
      return
    fi
  fi
  if [ "$DRY_RUN" = 1 ]; then
    log "Paseo app: would update $cur -> $latest"
    return
  fi
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/paseo-app.XXXXXX")
  if ! curl -fsSL --max-time 900 -o "$tmp/$zip" "https://github.com/getpaseo/paseo/releases/download/v$latest/$zip"; then
    log "Paseo app: download FAILED"; rm -rf "$tmp"; return
  fi
  got=$(shasum -a 512 "$tmp/$zip" | awk '{print $1}' | xxd -r -p | base64)
  if [ "$got" != "$sha" ]; then
    log "Paseo app: sha512 mismatch, aborted"; rm -rf "$tmp"; return
  fi
  ditto -x -k "$tmp/$zip" "$tmp/x" || { log "Paseo app: unzip FAILED"; rm -rf "$tmp"; return; }
  team_old=$(codesign -dv "$APP_PATH" 2>&1 | awk -F= '/^TeamIdentifier/ {print $2}')
  team_new=$(codesign -dv "$tmp/x/Paseo.app" 2>&1 | awk -F= '/^TeamIdentifier/ {print $2}')
  if ! codesign --verify --deep --strict "$tmp/x/Paseo.app" 2>/dev/null || [ -z "$team_new" ] || [ "$team_new" != "$team_old" ]; then
    log "Paseo app: signature check failed (team '$team_new' vs '$team_old'), aborted"; rm -rf "$tmp"; return
  fi
  # Copy next to the target first so the final swap is a same-volume rename.
  local staged="${APP_PATH%/*}/.Paseo.$latest.staged.app"
  rm -rf "$staged"
  ditto "$tmp/x/Paseo.app" "$staged" || { log "Paseo app: staging copy FAILED"; rm -rf "$tmp" "$staged"; return; }
  if [ "$was_running" = 1 ]; then
    osascript -e "tell application id \"$APP_BUNDLE_ID\" to quit" >/dev/null 2>&1
    for _ in $(seq 1 30); do app_running || break; sleep 1; done
    if app_running; then log "Paseo app: did not quit, aborted"; rm -rf "$tmp" "$staged"; return; fi
  fi
  # Quitting lets the app's own Squirrel/ShipIt install an update it staged earlier. Swapping
  # the bundle while ShipIt moves it corrupts both, so wait for ShipIt and re-read the version.
  for _ in $(seq 1 60); do pgrep -f "$APP_BUNDLE_ID.ShipIt" >/dev/null 2>&1 || break; sleep 1; done
  if pgrep -f "$APP_BUNDLE_ID.ShipIt" >/dev/null 2>&1; then
    log "Paseo app: built-in installer still running, aborted"; rm -rf "$tmp" "$staged"; return
  fi
  cur=$(defaults read "$APP_PATH/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)
  if ! version_gt "$latest" "$cur" && codesign --verify --deep --strict "$APP_PATH" 2>/dev/null; then
    log "Paseo app: built-in installer already brought it to $cur"
    rm -rf "$tmp" "$staged"
    [ "$was_running" = 1 ] && open -g -a "$APP_PATH"
    return
  fi
  mv "$APP_PATH" "$tmp/Paseo.previous.app" && mv "$staged" "$APP_PATH" || {
    log "Paseo app: replace FAILED, restoring"
    [ -d "$APP_PATH" ] || mv "$tmp/Paseo.previous.app" "$APP_PATH"
    rm -rf "$staged"
    return
  }
  if ! codesign --verify --deep --strict "$APP_PATH" 2>/dev/null; then
    log "Paseo app: installed bundle failed verification, restoring previous"
    rm -rf "$APP_PATH"; mv "$tmp/Paseo.previous.app" "$APP_PATH"
    [ "$was_running" = 1 ] && open -g -a "$APP_PATH"
    return
  fi
  # An older update staged by the built-in updater would otherwise be offered again.
  rm -rf "$HOME/Library/Caches/@getpaseodesktop-updater/pending"
  log "Paseo app: updated $cur -> $(defaults read "$APP_PATH/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)"
  [ "$was_running" = 1 ] && open -g -a "$APP_PATH"
  rm -rf "$tmp"
}

restart_daemon_if_pending() {
  [ -s "$PENDING_FILE" ] || return
  if [ "$NO_RESTART" = 1 ] || [ "$DRY_RUN" = 1 ]; then
    log "Paseo daemon: restart pending ($(tr '\n' ';' <"$PENDING_FILE")), not restarting in this mode"
    return
  fi
  if ! launchctl print "gui/$(id -u)/$DAEMON_LABEL" >/dev/null 2>&1; then
    log "Paseo daemon: no $DAEMON_LABEL LaunchAgent (desktop-managed daemon restarts with the app)"
    rm -f "$PENDING_FILE"
    return
  fi
  # Wait inside this run (its own launchd job, so the restart cannot kill it) for running
  # agents to finish; give up after RESTART_WAIT_SECONDS and retry on the next run.
  local running waited=0
  while :; do
    running=$(running_agent_count)
    [ "$running" = 0 ] && break
    if [ "$waited" -ge "$RESTART_WAIT_SECONDS" ]; then
      log "Paseo daemon: restart pending, $running agent(s) still running after ${waited}s, will retry"
      return
    fi
    sleep 60; waited=$((waited + 60))
  done
  log "Paseo daemon: restarting for $(tr '\n' ';' <"$PENDING_FILE")"
  launchctl kickstart -k "gui/$(id -u)/$DAEMON_LABEL"
  local ver=""
  for _ in $(seq 1 30); do
    sleep 2
    ver=$(paseo daemon status --json 2>/dev/null | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("daemonVersion") or "")
except Exception: pass')
    [ -n "$ver" ] && break
  done
  if [ "$ver" = "$(paseo --version 2>/dev/null)" ]; then
    log "Paseo daemon: running $ver"
    rm -f "$PENDING_FILE"
  else
    log "Paseo daemon: after restart reports '${ver:-unreachable}', expected $(paseo --version 2>/dev/null); will retry"
  fi
}

check_daemon_drift() {
  # Catch updates made by hand: daemon older than the installed CLI also needs a restart.
  local dv cv
  dv=$(paseo daemon status --json 2>/dev/null | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("daemonVersion") or "")
except Exception: pass')
  cv=$(paseo --version 2>/dev/null)
  if [ -n "$dv" ] && [ -n "$cv" ] && [ "$dv" != "$cv" ] && ! grep -q "daemon $dv" "$PENDING_FILE" 2>/dev/null; then
    log "Paseo daemon: running $dv but CLI is $cv"
    mark_restart "daemon $dv->$cv"
  fi
}

install_launchagent() {
  local plist="$HOME/Library/LaunchAgents/$LABEL.plist" script
  script="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
  mkdir -p "$STATE_DIR" "$HOME/Library/LaunchAgents"
  cat >"$plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>Label</key>
	<string>$LABEL</string>
	<key>ProgramArguments</key>
	<array>
		<string>/bin/bash</string>
		<string>$script</string>
	</array>
	<key>StartInterval</key>
	<integer>$INTERVAL</integer>
	<key>RunAtLoad</key>
	<false/>
	<key>ProcessType</key>
	<string>Background</string>
	<key>StandardOutPath</key>
	<string>$LOG_FILE</string>
	<key>StandardErrorPath</key>
	<string>$LOG_FILE</string>
</dict>
</plist>
EOF
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
  launchctl bootstrap "gui/$(id -u)" "$plist" && echo "installed $LABEL (every ${INTERVAL}s) -> $plist; log $LOG_FILE"
}

uninstall_launchagent() {
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
  rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
  echo "removed $LABEL"
}

ACTION=run
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --no-restart) NO_RESTART=1 ;;
    --app-now) APP_NOW=1 ;;
    --install-launchagent) ACTION=install ;;
    --uninstall-launchagent) ACTION=uninstall ;;
    --interval) shift; INTERVAL="$1" ;;
    -h|--help) sed -n '2,27p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

case "$ACTION" in
  install) install_launchagent; exit $? ;;
  uninstall) uninstall_launchagent; exit 0 ;;
esac

mkdir -p "$STATE_DIR"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  # A lock older than two hours is left over from a killed run.
  if [ -n "$(find "$LOCK_DIR" -maxdepth 0 -mmin +120 2>/dev/null)" ]; then
    rm -rf "$LOCK_DIR"; mkdir "$LOCK_DIR" || exit 0
  else
    log "another update run is active, exiting"; exit 0
  fi
fi
trap 'rm -rf "$LOCK_DIR"' EXIT

update_claude_code
update_npm_cli @openai/codex "Codex CLI"
update_npm_cli @getpaseo/cli "Paseo CLI"
update_paseo_app
check_daemon_drift
restart_daemon_if_pending
exit 0
