---
name: cliproxy-accounts
description: Register or release a Claude/Codex OAuth account on a local CLIProxyAPI when a shared team-plan account is handed between people. Use for "프록시 계정 등록", "프록시에서 계정 빼줘", "팀플랜 계정 넘겨", "cliproxy 계정 목록". Not for quota thresholds, proxy upgrades or direct CLI login.
---

# CLIProxy account hand-over

Team-plan accounts may be used by **one person at a time**. Releasing means the account is gone from this proxy and
from every direct login on this machine; registering means a fresh OAuth login that belongs to this proxy only. Never
copy or restore another person's token file — a hand-over is always release on one side, new login on the other.

Script: `scripts/cliproxy_accounts.py` (stdlib only). It reads the management key from `CLIPROXY_MANAGEMENT_KEY` or
`~/.config/ai-working/cliproxy-management-key` (the plain key, not the bcrypt hash in `config.yaml`) and the proxy at
`CLIPROXY_BASE_URL` (default `http://127.0.0.1:8317`). It never prints tokens.

## Register (receive an account)

1. `cliproxy_accounts.py list` — see current accounts, priority, prefix and direct logins on this machine.
2. Ask who handed it over only if the user did not say; confirm the previous holder has released it. If not confirmed,
   say so in the report — do not block the user.
3. Run in the background and relay the `OPEN_THIS_URL` line to the user:
   `cliproxy_accounts.py add <claude|codex> --email <account> [--priority N] [--prefix team1] [--from <person>]`
   - The browser must be signed in to **that** account. A different email is rolled back automatically.
   - Opened on the proxy machine: the localhost callback completes by itself. Opened on another device: the last page
     fails to load; get its full address from the user and run `finish --provider P --state S --url '<address>'`.
   - Re-registering an existing email keeps its priority and prefix unless overridden.
4. Report the `REGISTERED` line. A Codex file saved as `-free` usually shows the real plan after the first refresh.

## Release (give an account away)

1. `cliproxy_accounts.py remove <email|file> [--provider P] [--to <person>]`. No token backup is kept on purpose —
   a backup is a second live copy of a shared account.
2. Act on every `WARNING`:
   - **Direct login still uses the account** → log it out (`codex logout`, `claude auth logout`) only for that account.
   - **Prefix left without an account** → clients calling `<prefix>/<model>` fail until a replacement is registered
     with the same `--prefix`. Tell the user which consumers break.
3. Report `VERIFIED: gone from proxy` before telling the user the account can be handed over.

`ledger` shows this machine's add/remove history. It is a local record, not a team-wide lock.

## Boundaries

- Only touch accounts the user named. Deleting other accounts or `?all=true` needs explicit approval.
- Logging out a direct login is in scope only when it is the same account being released, or the user asked.
- Do not edit `config.yaml` (rotation thresholds, api keys) from this skill.
- If the proxy is unreachable, report it; do not start a second proxy or use `--claude-login` against a running one.
