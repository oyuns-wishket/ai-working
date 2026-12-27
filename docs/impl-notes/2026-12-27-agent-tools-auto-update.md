# Agent tool auto-update (Paseo, Claude Code, Codex)

## Goal

A newly released model (here Opus 5.6) was usable from the terminal and through the local CLIProxy, but did not appear
in Paseo. The owner asked to update Paseo and both backends now, explain why this keeps happening, and make new models
show up in Paseo on their own from now on. The owner works on the host Mac from a laptop over a private network, so the
host is where the daemon, and therefore the model lists, live.

## Root cause (measured on the host)

| Component | Before | Latest | Why it did not move |
|---|---|---|---|
| Paseo CLI / daemon | 0.15.4 | 0.22.4 | npm-global package, no auto-updater. The Claude model manifest is compiled into `@getpaseo/server`; `claude-opus-5-6` / `claude-sonnet-5-6` exist only from the newer server (manifest diff checked with `npm pack`). |
| Running daemon | 0.15.4, up since early December | — | Even an upgraded CLI is not used until the LaunchAgent daemon restarts. Nothing restarted it. |
| Paseo desktop app | 0.19.1 | 0.22.4 | Update mode "automatic" downloads and stages, but installs only on app quit (`installUpdateOnQuit`). A host app that is never quit kept a staged 0.22.0 for a week. |
| Claude Code (native) | 2.1.340 | 2.1.358 | Last self-update was weeks earlier; Paseo spawns `--output-format stream-json` sessions, which do not trigger the interactive updater. Opus 5.6 requires `minimumClaudeCodeVersion` 2.1.354, so Paseo would hide it even with a new manifest. |
| Codex CLI | 0.179.0 | 0.180.0 | npm-global, no auto-updater. Codex models come from `codex app-server` `model/list`. |

The proxy was not the cause: it already listed and answered `claude-opus-5-6`.

## Changes

- `skills/agent-environment/scripts/update_agent_tools.sh` (new):
  - upgrades Claude Code (`claude update`), Codex CLI and Paseo CLI (npm) only when a newer version exists;
  - upgrades the desktop app from the official release feed: respects `rolloutHours`, checks sha512 from
    `latest-mac.yml`, requires a valid signature from the same Team ID as the installed app, stages next to the
    target, waits for the app's own ShipIt installer, swaps by rename, re-verifies and rolls back on failure; replaces
    an open app only after 15 minutes of console idle (or `--app-now`);
  - records a pending daemon restart after any upgrade, and also when the running daemon version differs from the CLI
    (catches manual upgrades); restarts the LaunchAgent daemon only when `paseo ls` reports no running agent, waiting
    up to 25 minutes inside the run and otherwise retrying next run; verifies the daemon reports the CLI version;
  - `--install-launchagent [--interval]` writes `com.ai-working.agent-tools-update` (hourly, background, log under
    `~/.local/state/ai-working/`); `--dry-run`, `--no-restart`, `--uninstall-launchagent`.
- `skills/agent-environment/SKILL.md`: routing entry for "new model missing in Paseo / keep tools current".
- CI: `bash -n` covers the new script.

## Rationale and rejected alternatives

- Restarting the daemon inside an agent session kills that session (known from an earlier incident), so the restart
  belongs to a separate launchd job that waits for idle, not to the agent.
- Relying on the app's "automatic" mode alone was rejected: it never installs while the host app stays open.
- Patching the model manifest or adding raw model ids via settings was rejected: it drifts from upstream and still
  misses the Claude Code version gate.
- `npm install` script warnings (node-pty etc.) were checked: node-pty ships darwin-arm64 prebuilds and a PTY spawn
  succeeded, so no `allow-scripts` change was made.

## Deviation

- First app replacement attempt collided with the app's own ShipIt: quitting the app made ShipIt install the staged
  0.22.0 while the script copied 0.22.4 into the same path, leaving a mixed bundle that failed signature check. The
  previous and new bundles were intact in the temp dir; the verified 0.22.4 bundle was installed by hand
  (`codesign --verify --deep --strict` and `spctl -a` accepted, notarized). The script now stages first, waits for
  ShipIt, re-reads the version, swaps by rename, verifies and rolls back, and clears the stale staged update.

## Verification

- `shellcheck -S warning` clean; `--dry-run` reported each component correctly.
- Claude Code 2.1.340 → 2.1.358, Codex 0.179.0 → 0.180.0, Paseo CLI 0.15.4 → 0.22.4, app 0.19.1 → 0.22.4 (signature
  and Gatekeeper accepted, relaunched, its updater reports `hasUpdate: false`).
- The new server manifest contains `claude-opus-5-6` and `claude-sonnet-5-6` (min Claude Code 2.1.354, now satisfied).
- Daemon restart is left to the installed job, which fires once no agent is running; follow-up: confirm
  `paseo daemon status` reports 0.22.4 and `paseo provider models claude` lists Opus 5.6.

## Open follow-ups

- The laptop runs its own desktop app with a built-in daemon in automatic mode; it reads models from the host daemon
  when connected to it, so the host job is what matters. Laptop CLIs are not installed there.
