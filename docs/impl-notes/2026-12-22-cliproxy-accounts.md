# CLIProxy account hand-over skill

## Goal

Team-plan Claude/Codex accounts rotate between teammates through each person's local CLIProxyAPI. The owner wanted
one skill call to register an account (with a fresh OAuth login) or release it, and the old `cswap` switcher removed.
The organization rule behind this is "one person per team-plan account at a time, never concurrent".

## Request and approvals

- Requested: a skill that registers/releases proxy accounts from account details, OAuth handled inside the flow;
  remove `cswap` entirely; remove one Codex account from the proxy and log the Codex CLI out on this machine.
- Asked mid-task: review whether this skill plus a team convention actually enforces the one-person rule.
- Publication: this repository's history rule puts commit/push in scope of SSOT changes.

## Changes

- New `skills/cliproxy-accounts/` with `scripts/cliproxy_accounts.py` (stdlib only) and unit tests.
  - `add <claude|codex> --email E`: calls the Management API `GET /v0/management/<provider>-auth-url?is_webui=true`,
    which makes the running proxy listen on the provider's localhost callback port and save the token itself. Polls
    `get-auth-status`; a different logged-in email is rolled back by deleting the newly created file. Re-registering an
    email keeps its previous `priority` and `prefix`. Failure or interruption cancels the session
    (`DELETE /oauth-session`) so the callback port is released.
  - `finish`: submits a callback address copied from another device (`POST /oauth-callback`).
  - `remove`: deletes by email or file name with **no token backup**, verifies absence, warns when the removed account
    was the last one carrying a model prefix, and warns when a direct Claude/Codex login on this machine still uses it.
  - `list`, `ledger`: accounts with priority/prefix plus direct logins flagged when they duplicate a proxy account;
    a local JSONL hand-over log.
- `cswap` removed from `agent-environment` (reference deleted, routing and setup table point to the new skill), README
  and sync guidance.

## Rationale and rejected alternatives

- Management API instead of `cli-proxy-api --claude-login`: the CLI flag starts a second process that can collide with
  the running proxy's callback port and must be restarted per login; the API path is what the bundled TUI uses and
  needs no restart.
- No backup on release: a backup is a second live copy of a shared account, which is exactly what the rule forbids.
  Earlier local practice kept backups; this skill intentionally stops that for shared accounts.
- No team-wide lock implemented here: there is no shared store every teammate can reach today. Building one is a team
  decision, so the skill keeps a local ledger and reports the gap (see follow-ups).

## Verification

- `python3 -m unittest discover -s skills/cliproxy-accounts/tests -p 'test_*.py'` — 6 tests OK.
- Live proxy: `list` printed the account with priority and prefix and flagged direct logins; `remove` on an unknown
  email returned `NOT_FOUND` with exit 1.
- Live OAuth session: auth-url returned a provider URL and state, the callback port started listening, status was
  `wait`, cancel returned `cancelled`, status became `unknown or expired state`, and the callback port closed.
  A full browser login was not run in this session (it needs the target account's browser login).
- `python3 scripts/validate_skills.py`, `python3 scripts/public_audit.py --history` — see the commit's CI run.

## Policy review (one person per account)

The skill makes a correct hand-over cheap and checkable on one machine. It does not by itself enforce the rule:

1. It only sees the local proxy and local direct logins. Whether the previous holder released the account is
   self-reported.
2. A new OAuth login is not known to revoke tokens held elsewhere (unverified for both providers). If the giver skips
   `remove`, two people hold working tokens.
3. One person can still create concurrency alone: the same account in the proxy and in a direct CLI login on another
   machine, or several team accounts parked in one proxy.
4. The ledger is local; nobody else can see who holds an account now.

Needed on top of the skill for the rule to hold: a shared holder record that is updated at release and at register
(the `VERIFIED` and `REGISTERED` lines are the evidence), "release before register" as the convention, holding only
accounts in active use, and a provider-side session sign-out on hand-over if the account settings offer one
(unverified).

## Follow-ups

- Team decision on the shared holder record (channel thread, sheet or a small shared service).
- Verify whether a new OAuth login or a password change invalidates an older refresh token for each provider.
