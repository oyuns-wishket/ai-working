# Claude × Codex shared environment

## Canonical layout

| Concern | Canonical source | Claude resolution | Codex resolution |
|---|---|---|---|
| Personal global policy | `global/CLAUDE.md` | marker-managed import in `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` generated managed block |
| Reusable workflow | `skills/<name>/SKILL.md` | `~/.claude/skills/<name>` per-skill symlink | `~/.agents/skills/<name>` per-skill symlink to the same source |
| Workspace/repo guidance | repository `AGENTS.md` / `CLAUDE.md` | native `CLAUDE.md` loading | native `AGENTS.md`; Codex fallback recognizes `CLAUDE.md` where configured |
| Hooks, permissions, credentials | local machine configuration | Claude-specific | Codex-specific |

`global/CLAUDE.md` is the policy SSOT. Write it in tool-neutral language. Do not fork it into a Codex-only document. A same-machine edit is visible to both agents immediately through the links.

## Cross-Mac routine

On the machine where the source changed:

1. Inspect the repo diff and test it.
2. Commit and push the changed public `ai-working` repo according to the current authorization.

On the other Mac:

```bash
"$AI_WORKING_ROOT/bootstrap.sh" --status
"$AI_WORKING_ROOT/bootstrap.sh" --pull
"$AI_WORKING_ROOT/bootstrap.sh" --status
```

Resolve `AI_WORKING_ROOT` from the installed skill symlink or the current checkout before running these commands. Never infer it from another person's username.

`--pull` fast-forwards first, then applies the manifest idempotently. It backs up a replaced local real file under `~/.claude/backups/consortium-*`; it must not be used as a substitute for inspecting a dirty Git worktree.

## What bootstrap restores

- Claude's marker-managed global-rule import.
- Codex `~/.codex/AGENTS.md` is a real file whose first block is generated from `global/CLAUDE.md` (`scripts/render_instructions.py`). Content outside that block, such as the Flowpass installer's `<!-- flowpass:start -->` block, is preserved. Never symlink it back: installers that append blocks would write into the public repository.
- Every source skill individually linked into `~/.claude/skills/` and `~/.agents/skills/`. `link_skill` never touches a destination that resolves to the same physical path as the source.
- Workspace guidance declared in `manifest.json`.
- One shared governance manifest rendered for both platforms, with provider event adapters.
- Machine-local runtime profile: preserve unrelated UI hooks, apply the selected native status display and optional plugin choices, and migrate only already-canonical local preferences.

## Machine-local integrations

MCP registrations, account tokens, trust levels, TCC permissions, and provider-specific settings stay on each machine. Keep only their reusable setup procedure in `ai-working`; store live values in the provider's credential store or an ignored local config. Verify an integration with a real read-only tool call after installing it.

## Change rules

- Edit source skills and source rules in this repo. Both agents resolve the same file; platform-specific tool names are interpreted per the global platform-translation rule, not forked into adapters.
- A new skill under `skills/` becomes discoverable by both agents on every Mac after `bootstrap.sh` — no per-skill registration.
- Never put tokens, `~/.claude.json`, Keychain contents, `cswap` account exports, or machine-only launchd/TCC state in this repo.
- A hook may enforce a rule on one platform; the rule itself remains global policy. Do not claim a hook is shared merely because the intent is shared.

## Runtime readiness and assets

After an authorized hook sync, inspect `python3 scripts/codex_hook_trust.py --ensure-instructions`, then apply the reviewed exact definitions with `--apply --ensure-instructions`. This queries the installed native app-server and verifies trust again; it does not start model calls or execute hooks. Disabled and unknown hooks are preserved. Unsupported CLI APIs are reported instead of guessing trust hashes.

Use `scripts/sync_agent_assets.py` for explicit home/project skill and instruction parity. Dry-run first; inspect conflicts, then apply authorized non-conflicting adapters and check again. Source paths and plugin choices remain in local configuration. Provider-bundled internals, conversation logs, generated caches and private memories are not shared policy.

## Native workflow profile

OMC is optional. The shared multi-agent workflow uses native Claude/Codex subagents and bounded task contracts. With `omc_mode: "removed"`, the local profile disables any lingering OMC plugin entry and removes its skip-hook environment setting. `native_statusline: true` replaces an OMC status display with the linked `scripts/statusline.mjs`; custom unrelated status commands are preserved. It shows only model, project directory and native context usage when supplied, without network, filesystem scans or cost estimates.

External domain skills may remain registered from their original sources. Generic development workflow roles are consolidated under `dev-protocol`, `multi-agent-dev`, `ssotify` and `systematic-debugging`; see [skill ownership](../../../docs/skill-consolidation.md). Do not restore retired Superpowers entrypoints just to satisfy an old skill name. Preserve the external source cache for existing sessions. Each Mac keeps its own external registry, so pulling public Git alone does not retire external links on that Mac.

## Fresh machine and hook checks

Read the repository README and bootstrap implementation for current dependencies; install only missing prerequisites. Keep existing provider settings/plugins, and use the native application for login or OS permissions that require the user. No orchestration plugin is required.

Run bootstrap dry-run, apply, then status. The repository hook tests exercise harmless inputs and blocked-operation fixtures without touching live databases. Run `node --test tests/*.test.mjs` for behavioral verification instead of attempting a real migration as a hook test. Startup issue/disk context is optional, so its absence alone is not a failure.
