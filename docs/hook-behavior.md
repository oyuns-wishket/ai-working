# Hook behavior and local workspace configuration

`bootstrap.sh --status` checks installed files and wiring. `node --test tests/*.test.mjs` exercises hook behavior
under temporary homes without running migrations or modifying live projects. `node scripts/check_environment.mjs
--project <project-path> --json` reports local workspace matching and handoff size without writing files.

## Workspace scope

The advisory branch and implementation-note hooks read `$XDG_CONFIG_HOME/ai-working/workspaces.json`
(default `~/.config/ai-working/workspaces.json`):

```json
{
  "schema_version": 1,
  "workspace_roots": ["~/projects", "~/personal-projects"],
  "excluded_roots": ["~/personal-projects/ai-working"]
}
```

Paths stay machine-local. Roots accept absolute paths and `~/`; exclusions apply to a directory and its descendants.
Matching respects directory boundaries and resolves symlinks. Git worktrees outside a root inherit the owning
repository's workspace; an excluded repository stays excluded in its worktrees. The personal SSOT can be excluded
when its direct-main synchronization convention differs from application branches.

`AI_WORKING_PROJECTS_ROOT` preserves the old single-root override and takes precedence over the file.
`AI_WORKING_WORKSPACES_CONFIG` selects a different file. Without either setting the legacy `~/aidp` default remains.
An explicit empty `workspace_roots` array disables these advisory checks. Invalid configuration produces a diagnostic
instead of falling back to a broader root. This setting does not register wiki mappings or install workspace rules.

## Current context

The session-start hook selects a bounded excerpt of current handoff sections and points to the source for further
reading. Historical content remains on disk. A missing helper never triggers a full-document fallback; rerun bootstrap
to restore the installed helper. Keep current actions, decisions, and blockers in their existing canonical sections;
read completed history only for tasks that need it.

Claude consumes the session-start hook. Codex follows the same bounded-reading policy in `dev-protocol`; this change
does not assume that Codex runs Claude's SessionStart event. The installed helper is also callable directly.

## Per-prompt wiki context

`prompt-wiki-context.mjs` runs on every submitted prompt. In a project that `project-wiki-context` resolves to a
healthy wiki binding it calls `route --record --sample-kind development` with the prompt text (code fences removed,
at most 400 characters; a multi-session lane prompt contributes only its `## Task`/`## Acceptance criteria`/`## Goal`
sections) and injects titles, types, the note's own one-line summary (first `> ` line or `## 요약` paragraph, at most 160
characters), absolute paths and section line ranges of at most four documents scoring at least 40 (generic prompts such
as "commit and open a PR" match every note at about 30), capped at 3200 bytes. A mostly non-Korean prompt that names
issues (`#1754`) is enriched with up to three issue titles from `gh issue view` (2.5 s each) because the wiki is Korean. Bodies are never
injected; the summary lets the agent judge relevance and open only what the task needs before deciding. Documents
already suggested in the same session are skipped, so follow-up prompts stay silent unless the topic changes.

Since 2026-11-30 each line also names why the note was picked (별칭·태그·업무 경로·구절·단어·유사 표기·연결 문서), shows
`의미` when the local semantic index matched it, `[진행 기록]` for a `type: record` note (the work in progress to continue) and `⚠검토기한 <date> 지남` for an overdue note
that is still served. Non-Git work folders read common AIDP knowledge when the wiki owner opts in, and sessions inside the
knowledge repository's customer folder read that customer's scope; see the registry contract.

The hook is silent for prompts shorter than 12 characters, slash commands, system-generated turns (background task
notifications, cross-session messages, interruption notices — `UserPromptSubmit` fires for those too), unconnected or unhealthy projects, and
resolver failures or timeouts (4 seconds). `AI_WORKING_PROMPT_WIKI=0` disables it. Session state lives in
`~/.local/state/ai-working/prompt-wiki/`. Each injection carries the route trace id so retrieval feedback can be
closed as described in `project-wiki-context`.

## Flowpass input rules

`flowpass-input-rules.mjs` runs before every Flowpass MCP tool call (`^mcp__.*flowpass.*` matches the Claude plugin
name `mcp__plugin_flowpass_flowpass__*` and the Codex server name `mcp__flowpass__*`). Lookup tools pass untouched:
`flowpass_start`, `flowpass_status`, `flowpass_read`, `flowpass_discover`, `flowpass_guide`, `flowpass_board`,
`flowpass_options`, `flowpass_context`, `flowpass_begin_run`, `flowpass_feedback_list`. Every other tool counts as
input, including ones the plugin adds later.

The first input call of each user request (`prompt_id` on Claude, `turn_id` on Codex) is denied once. The denial reason
carries the full text of `global/flowpass-input-rules.md`, so the agent reads the rules before anything reaches the
server and then calls the same tool again. Context attached to this event would arrive next to the tool result, after
the save, so the hook denies instead. Further input calls in the same request run normally. Three cases repeat the
hold: a call that arrives within 1.5 seconds of the delivery (issued in the same message, composed before the rules
were seen) is denied with a one-line notice; a subagent (`agent_id`) gets its own delivery; and a request that is still
running ten minutes later, or a runtime that reports no request id, gets the rules again.

The rules file is linked to `~/.claude/hooks/flowpass-input-rules.md` by `manifest.json`, so an edit to the canonical
file applies to the next call without rerunning bootstrap. If the file cannot be read or the delivery record cannot be
written, the call goes through and the user sees a warning; the hook never leaves Flowpass input blocked. Delivery
records live in `~/.local/state/ai-working/flowpass-input-rules/<session-id>.json`.

The hook sees MCP tool calls only. Input sent to Flowpass another way, such as a direct HTTP call from a shell, is
covered by the global rule that points to the same file, not by this hook.

Bootstrap installs the hook on every machine. On a machine with no Flowpass MCP server it never fires.

## Screening harness

`screening-harness.sh` is registered for `PreToolUse` and `PostToolUse` (shell tool only), `Stop` and `SubagentStop`.
It hands the event to the shared adapter in the `fde-screening` skill and has no effect on other work. A call that
does not invoke the adapter returns nothing. A machine where the skill is not linked, or where no screening bundle is
registered in `~/.config/ai-working/screening.json`, is unaffected: the dispatcher exits 0 without output.

For an adapter call it enforces the registered bundle's step order. `start` and `step` receive a one-call receipt
before they run, and a step counts as invoked only when its complete canonical instructions came back in the tool
result. The bundle's engine rejects a `record` without that invocation. An adapter call that cannot be checked (no
registered bundle, a step out of order, a run that belongs to another session) is denied; nothing else is ever denied.
On `Stop` and `SubagentStop` an unfinished run that belongs to the stopping session is reported back, up to the
bundle's block limit.

Evaluation criteria, applicant material and run records are never in this repository. They stay in the registered
private bundle and under `~/.local/state/ai-working/screening/`. Setup is in `skills/fde-screening/references/setup.md`.

## Paseo workspace title

Paseo names a workspace from the first prompt and reads its style only from the repository's
`paseo.json` (`metadataGeneration.title.instructions`); there is no machine-wide setting. For repositories without
that entry, non-Git folders, and new clones, the session-start hook adds one line giving the agent the exact
`paseo workspace rename <workspaceId> "<title>"` command for a Korean title of at most ten characters. It uses the CLI
because the Paseo MCP reaches agents only when the daemon's `mcp.injectIntoAgents` is on; a sandboxed agent that cannot
reach the daemon retries with escalation. The check is read-only: it resolves `PASEO_AGENT_ID` to its workspace in
`$PASEO_HOME` and stays silent outside Paseo, without `paseo` on `PATH`, for internal agents, for workspaces older than
ten minutes (a title the user chose is never overridden), when the repository already carries the instructions, and when
the title is already short Korean. A rename made before Paseo's own generated title arrives is kept, because Paseo
replaces only an empty or first-prompt placeholder title. The rename itself is the agent's action, so it depends on the
model following the line; `skills/paseo-setup/scripts/title_style.py` remains the deterministic path.

## Approval behavior

`dev-protocol` owns scope and approval interpretation. Hooks can check explicit execution markers and project safety
policies, but cannot infer approval from a conversation. After checking the actual prior authorization and dry-run,
the agent passes the existing confirmation marker. It asks only about a new destructive change, unapproved production
scope, or another action outside the user's request. A marker alone is not evidence of user authorization.

## Regression coverage

- Oversized/multilingual handoffs, omitted sections, preserved source content, and missing helpers.
- Multiple roots, similarly named siblings, exclusions, symlink escapes, and detached-location worktrees.
- Migration dry-runs and already-confirmed commands accepted; unconfirmed writes rejected.
- Bootstrap preservation of unrelated hooks and repeated installation with zero changes.
- Flowpass input hold: one delivery per request, lookups untouched, both runtime naming schemes, fail-open paths.
- Screening dispatcher: silent without the skill, unrelated commands untouched, an adapter call without a registered bundle denied.

Natural-language decisions also need scenario review: a request to deploy an already specified development change,
a new destructive production change, and a small change within an existing UI should lead to different decisions.
Passing shell tests does not prove that a model will interpret every instruction correctly.

## Lean defaults and actual parity

`global/governance-hooks.json` is the single policy definition for both runtimes. Bootstrap renders native Codex matchers/context budgets. Startup combines bounded metadata and handoff in one registration. GitHub issue and disk scans are opt-in (`AI_WORKING_STARTUP_ISSUES=1`, `AI_WORKING_STARTUP_DISK=1`). Per-edit lint/reminders and HANDOFF sync registrations are removed; the retired HANDOFF program is a harmless no-op even if an old registration remains elsewhere. Agents still update HANDOFF and run meaningful final verification under the same shared rules.

The resource guard exits before OS/Docker probes for unrelated tool calls. Ownership requires attributable successful output plus immutable container IDs; snapshots, new names, failed/pending commands and legacy claims never authorize cleanup. Both runtimes track a plain Docker run/create returning an exact full container ID. Structured successful responses can also confirm explicit Docker start and scoped Supabase starts. Native Codex Bash hooks currently return plain output without an exit code, so ambiguous start/Supabase results require manual Rule 16 cleanup. Compose, wrappers, compound commands and changed stack identities also remain manual. Docker Desktop quits only after successful empty-running-container detection. No live Docker was used for regression tests. Under memory pressure (free below 15% or swap at least 8 GB) it also lists up to three dev servers (`next dev`, `next-server`, `vite`, `nuxt`/`astro`/`remix dev`, webpack serve) whose macOS `footprint` is at least 4 GB, with PID, size and working directory. `footprint` counts compressed and swapped pages that `ps` RSS leaves out. It never stops them; agents follow the dev server section of `dev-protocol/references/local-operations.md`. Without `footprint` (Linux) the list stays empty, and a probe that exceeds the hook timeout only drops that turn's context.

Native Codex maps exec_command to Bash and runs hooks for nested code-mode calls; write_stdin input has no separate PreToolUse. SessionEnd is main-thread-only and capped at three seconds, so cleanup is detached. The shell pattern guard is best effort, not an execution sandbox; quoted SQL and newline command boundaries have regression coverage.

Paseo archive can terminate a provider without its native SessionEnd hook running.
The optional [Paseo resource cleanup plugin](../plugins/paseo-resource-cleanup/README.md)
handles the official archive event for Claude and Codex, waits for a matching
archived/closed snapshot, and invokes only the resource guard with the native
session ID. It does not synthesize other SessionEnd hooks. Native and plugin
cleanup share an OS `flock` via the installed Python helper; dead processes release
the lock without PID-based reclamation races. Docker ownership markers are kept until the detached worker verifies completion.
Failures keep markers for retry. Worker execution has a separate per-session lock.
Archive success is not a cleanup-completion receipt; check plugin logs and actual
resources. Installation/reload is explicit and machine-local, not automatic in bootstrap.

Changing a Codex hook definition can invalidate native trust. Run `python3 scripts/codex_hook_trust.py --ensure-instructions` to inspect, then `--apply --ensure-instructions` after reviewing the authorized installed changes. It uses native currentHash/version checks and re-reads readiness. It preserves disabled hooks and refuses to trust unknown definitions. A matching bootstrap status and a zero managed trust-review count are separate checks; neither proves every possible shell command is covered.

## Local plugin and preference profile

`~/.config/ai-working/runtime-profile.json` optionally controls `lean_omc` and an explicit `disabled_claude_plugins` list. Bootstrap preserves unrelated settings, skips OMC keyword/skill auto-routing, and removes its old unconditional wrapper block with backups. It removes a local Interaction Principles section only when the same body is already canonical. OMC's own wiki/memory hooks do not all honor these skip tokens; they are separate from the configured project knowledge registry and require their own scoped review. Superpowers startup has no individual skip flag; disabling its plugin is an explicit local profile choice, never a cache edit.

External app status hooks are preserved. Native UI definitions whose registration index changes may require trust restoration; match the exact reviewed command and previously trusted native hash rather than accepting every installed hook.

## Removing optional orchestration

A selected local `omc_mode: "removed"` prevents OMC routing settings from being restored and disables any lingering plugin entry. Native plugin uninstall is a separate reviewed operation; bootstrap does not delete plugin registries, caches, memory or project data. The optional `native_statusline` display reads Claude's supplied JSON only and does not call a plugin, shell command or network API. Existing sessions can retain old MCP processes until they end; no cross-session process termination is performed.

Use shared native subagent contracts for exploration, implementation and independent review. Read-only instructions supplied to a general-purpose worker are a behavioral contract, not an OS-enforced sandbox; use explicit native tool restrictions when enforcement is needed. Specialized LSP/AST plugin capabilities are not claimed to be identical to shell/code-search substitutes.

## Temporary servers and disposable containers

Temporary HTTP/dev/build servers must use the installed launcher with the native
session ID shown in `TEMP_SERVER` context:

```sh
python3 ~/.claude/hooks/managed-server.py --session <native-session-id> start -- python3 -m http.server 8791 --bind 0.0.0.0
python3 ~/.claude/hooks/managed-server.py --session <native-session-id> cleanup
```

The launcher creates a new process group and records its supervisor PID, UID,
group ID and start time. It never adopts arbitrary PIDs. Native SessionEnd and
Paseo archive terminate registered groups, including ordinary child processes.
A program that explicitly creates a new OS session escapes the group and is not
supported by this launcher. Identity mismatches are preserved for investigation.
The supervisor terminates descendants when the main command exits as well.
Successful cleanup removes the temporary server log; failures retain it.

For disposable local test containers, use `docker run/create` with
`--label ai-working.disposable=true`. Immutable-ID ownership must still be
confirmed by the hook. The worker stops owned containers, then removes only
those with this label, without `-v`, `--force`, image deletion or global prune.
Unmarked container writable layers and all volumes remain preserved. Shell
wrappers and ambiguous outputs still require explicit cleanup; a label alone
never establishes session ownership.

Machine-local receipts are stored under
`~/.cache/ai-working-resource-guard/cleanup-results/<session-id>.json` and
`process-results/<session-id>.json`. `failed` retains ownership for another
SessionEnd/archive attempt. `stop-requested` for Docker Desktop is a CLI request,
not a verified VM shutdown. Missing receipts are not proof of completion.
Old, unowned servers/containers are not retroactively adopted or pruned.
