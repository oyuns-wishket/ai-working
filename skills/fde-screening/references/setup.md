# Shared screening setup

The public entrypoints and native adapter live in ai-working. The existing domain bundle remains the sole source of evaluation instructions, code, criteria and report assets. Never copy applicant material or private criteria into this repository.

1. Locate the existing complete resume/task bundles from their documented project or installer. Inspect project instructions and confirm both contain their engine, skills, policy, flow and supporting assets.
2. Write only their selected local paths to `~/.config/ai-working/screening.json`:

   ```json
   {"sources": {"resume": "/absolute/path/to/resume-plugin", "task": "/absolute/path/to/task-plugin"}}
   ```

   Paths refer to plugin roots containing `scripts/`, not the outer distribution directory. Use the same canonical source for both agents; no per-agent criteria copies. `AI_WORKING_SCREENING_CONFIG` can explicitly select a separate registry for tests. Test state is isolated with each bundle's state-directory environment variable and `XDG_STATE_HOME`.
3. Run the canonical `bootstrap.sh --dry-run`, inspect, then apply bootstrap and `--status`. The two skill directories link into both agent homes and the governance manifest installs the native adapter for PreToolUse, PostToolUse, Stop and SubagentStop.
4. Inspect `scripts/codex_hook_trust.py --ensure-instructions`; apply the reviewed managed definitions with `--apply --ensure-instructions`. Preserve unrelated untrusted hooks. Start a fresh agent session.
5. Run both adapter `doctor` commands, then use synthetic sample folders to verify native start → step → record. Explicitly verify record without invocation and skipped steps fail. Do not disable hook checking for a smoke test.

Codex entrypoints: `$fde-screening <folder>` and `$fde-task-screening <folder>`. Claude shared entrypoints: `/fde-screening <folder>` and `/fde-task-screening <folder>`. Existing domain-plugin slash commands remain available if separately installed.

The adapter translates native shell invocation into canonical instruction delivery. Pre checks order and issues a one-call receipt; the command prints the original step with runtime placeholders translated; Post verifies receipt, native session, tool call, step and instruction hash before recording invocation. It does not simulate the Claude Skill hook. A missing/failed/truncated instruction delivery cannot authorize recording. This is workflow enforcement within the current user account, not an OS security boundary against arbitrary filesystem writes.

Subagent hooks use the parent native session identity. Start runs in the parent, then delegate one run per worker. Per-run native invocation records preserve the worker's agent identity.

Reference: [Codex native hooks](https://learn.chatgpt.com/docs/hooks).

Shared-adapter runs use `~/.local/state/ai-working/screening/resume` and `task` by default. This keeps the original Claude plugin Stop hooks from also handling adapter runs; old records and in-progress plugin runs are preserved in their original locations. Explicit bundle state-directory overrides are respected. For isolated native CLI smoke tests, set `shell_environment_policy.inherit="all"` together with an explicit `shell_environment_policy.include_only` allowlist containing only PATH, HOME and the test-state variables so shell tools and hook processes see identical state roots.
