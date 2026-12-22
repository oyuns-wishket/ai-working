#!/usr/bin/env python3
"""Register and release CLIProxyAPI OAuth accounts through the Management API.

Commands:
  list                         show proxy accounts and local direct logins
  add <claude|codex>           start OAuth, wait for the callback, verify the email
  finish --state S --url URL   submit a callback URL copied from another device
  remove <email|file-name>     delete the account from the proxy (no token backup)
  ledger                       show the local hand-over log

Secrets are never printed. Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_BASE = "http://127.0.0.1:8317"
DEFAULT_KEY_FILE = "~/.config/ai-working/cliproxy-management-key"
DEFAULT_LEDGER = "~/.config/ai-working/cliproxy-accounts/ledger.jsonl"
AUTH_URL_PATH = {"claude": "anthropic-auth-url", "codex": "codex-auth-url"}
CALLBACK_PROVIDER = {"claude": "anthropic", "codex": "codex"}
CALLBACK_PORT = {"claude": 54545, "codex": 1455}


class ApiError(RuntimeError):
    pass


def management_key() -> str:
    key = os.environ.get("CLIPROXY_MANAGEMENT_KEY", "").strip()
    if key:
        return key
    path = Path(os.path.expanduser(os.environ.get("CLIPROXY_MANAGEMENT_KEY_FILE", DEFAULT_KEY_FILE)))
    if not path.is_file():
        raise ApiError(
            f"management key not found: set CLIPROXY_MANAGEMENT_KEY or create {path} "
            "(plain key, not the bcrypt hash stored in config.yaml)"
        )
    return path.read_text().strip()


def api(method: str, path: str, *, query: dict | None = None, body: dict | None = None) -> dict:
    base = os.environ.get("CLIPROXY_BASE_URL", DEFAULT_BASE).rstrip("/")
    url = f"{base}/v0/management/{path.lstrip('/')}"
    if query:
        url += "?" + urllib.parse.urlencode(query)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {management_key()}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:300]
        raise ApiError(f"{method} {path} -> HTTP {exc.code}: {detail}") from None
    except urllib.error.URLError as exc:
        raise ApiError(f"proxy unreachable at {base}: {exc.reason}") from None
    return json.loads(raw) if raw else {}


def auth_files() -> list[dict]:
    return api("GET", "auth-files").get("files", [])


def file_prefix(name: str) -> str:
    """Read only the prefix field from an auth file; tokens are discarded."""
    try:
        data = api("GET", "auth-files/download", query={"name": name})
    except (ApiError, json.JSONDecodeError):
        return ""
    return str(data.get("prefix") or "")


def match(files: list[dict], target: str, provider: str | None) -> list[dict]:
    target = target.strip().lower()
    out = []
    for f in files:
        if provider and f.get("provider") != provider:
            continue
        if target in {str(f.get("name", "")).lower(), str(f.get("email", "")).lower()}:
            out.append(f)
    return out


def jwt_email(token: str) -> str:
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload)).get("email", "")
    except Exception:
        return ""


def local_logins() -> dict[str, str]:
    """Direct (non-proxy) logins on this machine. Emails only."""
    out: dict[str, str] = {}
    claude_json = Path.home() / ".claude.json"
    if claude_json.is_file():
        try:
            acct = json.loads(claude_json.read_text()).get("oauthAccount") or {}
            if acct.get("emailAddress"):
                out["Claude Code direct login"] = acct["emailAddress"]
        except json.JSONDecodeError:
            pass
    codex_auth = Path.home() / ".codex" / "auth.json"
    if codex_auth.is_file():
        try:
            auth = json.loads(codex_auth.read_text())
            email = jwt_email((auth.get("tokens") or {}).get("id_token", ""))
            out["Codex direct login"] = email or f"auth_mode={auth.get('auth_mode')}"
        except json.JSONDecodeError:
            pass
    return out


def ledger_path() -> Path:
    return Path(os.path.expanduser(os.environ.get("CLIPROXY_LEDGER", DEFAULT_LEDGER)))


def ledger_write(entry: dict) -> None:
    path = ledger_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), **entry}
    with path.open("a") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def row(f: dict) -> str:
    state = "disabled" if f.get("disabled") else f.get("status", "?")
    msg = f" ({f['status_message']})" if f.get("status_message") else ""
    return (
        f"  {f.get('provider', '?'):7} {f.get('email', '?'):40} {state}{msg}"
        f"  priority={f.get('priority') or 0}  file={f.get('name')}"
    )


# ---------------------------------------------------------------- commands


def cmd_list(_: argparse.Namespace) -> int:
    files = auth_files()
    print(f"Proxy accounts ({len(files)}):")
    for f in sorted(files, key=lambda x: (x.get("provider", ""), -(x.get("priority") or 0))):
        prefix = file_prefix(f.get("name", ""))
        print(row(f) + (f"  prefix={prefix}" if prefix else ""))
    logins = local_logins()
    proxy_emails = {str(f.get("email", "")).lower() for f in files}
    print("Direct logins on this machine:")
    if not logins:
        print("  (none)")
    for where, email in logins.items():
        flag = "  << also in proxy: same account on two surfaces" if email.lower() in proxy_emails else ""
        print(f"  {where}: {email}{flag}")
    return 0


def wait_for_status(state: str, timeout: int) -> tuple[bool, str]:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            res = api("GET", "get-auth-status", query={"state": state})
        except ApiError as exc:
            return False, str(exc)
        status = res.get("status")
        if status == "ok":
            return True, ""
        if status == "error":
            return False, res.get("error", "unknown error")
        time.sleep(2)
    return False, "timed out waiting for the OAuth callback"


def cancel_session(state: str) -> None:
    try:
        api("DELETE", "oauth-session", query={"state": state})
    except ApiError:
        pass


def cmd_add(args: argparse.Namespace) -> int:
    provider = args.provider
    before = {f["name"]: f.get("modtime") for f in auth_files()}
    prior = match(auth_files(), args.email, provider) if args.email else []
    keep_priority = prior[0].get("priority") if prior else None
    keep_prefix = file_prefix(prior[0]["name"]) if prior else ""

    if args.email:
        for where, email in local_logins().items():
            if email.lower() == args.email.lower():
                print(f"WARNING: {where} on this machine already uses {email}. "
                      "Log it out first so the account is not used on two surfaces.")
    res = api("GET", AUTH_URL_PATH[provider], query={"is_webui": "true"})
    url, state = res.get("url"), res.get("state")
    if not url or not state:
        raise ApiError(f"unexpected auth-url response: {sorted(res)}")
    port = CALLBACK_PORT[provider]
    print("OPEN_THIS_URL:", url)
    print("STATE:", state)
    print(
        f"Log in as {args.email or 'the target account'} in that browser.\n"
        f"- Same machine as the proxy: the localhost:{port} callback completes automatically.\n"
        f"- Another device: the final page fails to load; copy its full address "
        f"(http://localhost:{port}/...) and run:\n"
        f"    {Path(__file__).name} finish --provider {provider} --state {state} --url '<address>'",
        flush=True,
    )
    try:
        ok, err = wait_for_status(state, args.timeout)
    except KeyboardInterrupt:
        ok, err = False, "interrupted"
    if not ok:
        cancel_session(state)
        print(f"FAILED: {err} (OAuth session cancelled; callback port released)")
        return 2

    after = auth_files()
    changed = [f for f in after if f.get("provider") == provider and before.get(f["name"]) != f.get("modtime")]
    if not changed:
        print("FAILED: OAuth reported success but no auth file changed; check proxy logs.")
        return 2
    saved = changed[0]
    email = str(saved.get("email", ""))
    created = saved["name"] not in before

    if args.email and email.lower() != args.email.lower():
        print(f"MISMATCH: logged in as {email}, expected {args.email}.")
        if created:
            api("DELETE", "auth-files", query={"name": saved["name"]})
            print(f"Removed the unintended registration {saved['name']}. Switch browser account and retry.")
        else:
            print(f"{saved['name']} already existed before this run and was only refreshed; left in place.")
        return 3

    patch: dict = {"name": saved["name"]}
    priority = args.priority if args.priority is not None else keep_priority
    prefix = args.prefix if args.prefix is not None else keep_prefix
    if priority is not None:
        patch["priority"] = priority
    if prefix:
        patch["prefix"] = prefix
    if len(patch) > 1:
        api("PATCH", "auth-files/fields", body=patch)

    ledger_write({"action": "add", "provider": provider, "email": email, "from": args.from_holder,
                  "file": saved["name"], "note": args.note})
    final = match(auth_files(), saved["name"], provider)
    print("REGISTERED:")
    print(row(final[0] if final else saved) + (f"  prefix={prefix}" if prefix else ""))
    if provider == "codex" and "-free" in saved["name"]:
        print("NOTE: saved as a free plan file; a token refresh usually reveals the real plan.")
    return 0


def cmd_finish(args: argparse.Namespace) -> int:
    api("POST", "oauth-callback",
        body={"provider": CALLBACK_PROVIDER[args.provider], "state": args.state, "redirect_url": args.url})
    print("Callback submitted. The waiting `add` run finishes the registration.")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    hits = match(auth_files(), args.target, args.provider)
    if not hits:
        print(f"NOT_FOUND: no proxy account matches {args.target!r}")
        return 1
    if len(hits) > 1 and not args.all:
        print("AMBIGUOUS: several files match; pass a file name or --all")
        for f in hits:
            print(row(f))
        return 1
    remaining = auth_files()
    for f in hits:
        prefix = file_prefix(f["name"])
        api("DELETE", "auth-files", query={"name": f["name"]})
        print("REMOVED:", row(f).strip() + (f"  prefix={prefix}" if prefix else ""))
        same_prefix = [
            o for o in remaining
            if o["name"] != f["name"] and o.get("provider") == f.get("provider")
            and not o.get("disabled") and prefix and file_prefix(o["name"]) == prefix
        ]
        if prefix and not same_prefix:
            print(f"WARNING: no other {f.get('provider')} account carries prefix '{prefix}'. "
                  f"Clients that call '{prefix}/<model>' will fail until a replacement is added with --prefix {prefix}.")
        ledger_write({"action": "remove", "provider": f.get("provider"), "email": f.get("email"),
                      "to": args.to_holder, "file": f["name"], "note": args.note})
    left = [f for f in auth_files() if str(f.get("email", "")).lower() in {str(h.get("email", "")).lower() for h in hits}]
    print("VERIFIED: gone from proxy" if not left else f"STILL_PRESENT: {[f['name'] for f in left]}")
    for where, email in local_logins().items():
        if email.lower() in {str(h.get("email", "")).lower() for h in hits}:
            print(f"WARNING: {where} on this machine still uses {email}; log it out before handing over.")
    return 0 if not left else 2


def cmd_ledger(args: argparse.Namespace) -> int:
    path = ledger_path()
    if not path.is_file():
        print("(empty)")
        return 0
    lines = path.read_text().splitlines()[-args.tail:]
    for line in lines:
        e = json.loads(line)
        who = f"from {e['from']}" if e.get("from") else (f"to {e['to']}" if e.get("to") else "")
        print(f"{e['at']}  {e['action']:6} {e.get('provider', ''):6} {e.get('email', '')}  {who}  {e.get('note') or ''}".rstrip())
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)

    a = sub.add_parser("add")
    a.add_argument("provider", choices=sorted(AUTH_URL_PATH))
    a.add_argument("--email", help="expected account; a different login is rolled back")
    a.add_argument("--priority", type=int, help="higher is used first; default keeps the previous value")
    a.add_argument("--prefix", help="model prefix such as team1; default keeps the previous value")
    a.add_argument("--from", dest="from_holder", help="who handed the account over")
    a.add_argument("--note")
    a.add_argument("--timeout", type=int, default=300)
    a.set_defaults(fn=cmd_add)

    f = sub.add_parser("finish")
    f.add_argument("--provider", choices=sorted(AUTH_URL_PATH), required=True)
    f.add_argument("--state", required=True)
    f.add_argument("--url", required=True, help="full callback address copied from the browser")
    f.set_defaults(fn=cmd_finish)

    r = sub.add_parser("remove")
    r.add_argument("target", help="email or auth file name")
    r.add_argument("--provider", choices=sorted(AUTH_URL_PATH))
    r.add_argument("--all", action="store_true", help="remove every file matching the email")
    r.add_argument("--to", dest="to_holder", help="who receives the account next")
    r.add_argument("--note")
    r.set_defaults(fn=cmd_remove)

    lg = sub.add_parser("ledger")
    lg.add_argument("--tail", type=int, default=20)
    lg.set_defaults(fn=cmd_ledger)

    args = p.parse_args()
    try:
        return args.fn(args)
    except ApiError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
