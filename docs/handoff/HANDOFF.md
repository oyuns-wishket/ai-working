# HANDOFF — ai-working

## Next actions
- MacBook sync for the 2026-12-08 consolidation was started remotely (`/tmp/macbook-ssot-sync.sh`, log `/tmp/macbook-ssot-sync.log` on the MacBook); the MacBook went to sleep before the result was collected. Read that log; if it does not end with `DONE`, rerun the script there.
- Skill SSOT consolidation (2026-12-08): the deck standard skill and the colleague design bundle builder now live here, and the screening entrypoints and work-portfolio are published. Other Macs: pull, remove the deck skill entry from the local external-assets registry, run bootstrap, run `skills/aidp-deck-standard/scripts/setup_assets.py --from <old copy>`, re-apply Codex hook trust, start a new session. See `docs/impl-notes/2026-12-08-skill-ssot-consolidation.md`.
- Shared resume/task screening entrypoints are installed locally for both agents; fresh Codex native invocation/record/next-step verification passed for both kinds. Start a new session to load the entrypoints and hooks. Private criteria stay in the selected domain source. See `docs/impl-notes/2026-11-23-screening-codex-ssot.md`. Published 2026-12-08; a machine without the skill or a registered bundle is unaffected by the hook.
- design-workflow now treats a deck spec supplied by a standard deck skill as the deck master (`small-feature`, no comps for layouts the builder stamps out; hand-written slides still get the new-expression check). Live for both agents on the first Mac and published; validators and tests pass locally; independent review findings folded in. Other machines need their normal pull/bootstrap. See `docs/impl-notes/2026-11-21-design-workflow-standard-deck-skill.md`.
- Flowpass input rules hook runs on the first Mac, the only machine where Flowpass is used, in both Claude Code and Codex. A rule text change needs only `global/flowpass-input-rules.md`. See `docs/impl-notes/2026-11-21-flowpass-input-rules.md`.
- Work portfolio skill locally installed for both agents; customer/partner audience and HTML deck default confirmed. Editable copy and private evidence stay separate from the deck. Validators and behavioral checks passed; published 2026-12-08. See `docs/impl-notes/2026-11-04-work-portfolio.md` for validation limits.
- Resource cleanup completion: managed temporary servers and explicitly disposable owned containers now have cleanup workers and receipts; installed locally and verified with a real temporary HTTP server. See `docs/impl-notes/2026-10-28-resource-cleanup-completion.md`.
- UI workflow preflight is strengthened and linked to both agents; validators and 80 Node/90 Python tests pass. No pending UI implementation; published changes are verified by public-safety CI. See `docs/impl-notes/2026-10-27-ui-workflow-preflight.md`.
- Paseo archive resource cleanup is locally installed and verified. SSOT publication authorized; other machines need pull/bootstrap plus explicit plugin installation/reload.

## Decisions & context
- `aidp-deck-standard` is edited only in `skills/aidp-deck-standard/`. Its logo and font are machine-local assets outside Git; `bundles/aidp-design/build.sh` packs them for colleagues. The copy on a feature branch of the team plugin clone and the old bundle folder outside any repository are historical.
- Screening bundles (criteria, engine, reports) stay in the private local hiring repository; only the entrypoints and the adapter are public. Team, installer, provider and project skills keep their owners; see `docs/skill-consolidation.md`.
- Standard deck skills call design-workflow, never the reverse. The deck skill owns values (colors, type, frame, components, motion); design-workflow owns mode, decision records, full-page verification and delivery. A brand guide alone is still not a deck spec.
- Flowpass input is gated by a deny-once PreToolUse hook per user request, not by injected context: context on that event arrives after the save. Rules text lives in `global/flowpass-input-rules.md`; lookups are allowlisted and everything else counts as input.
- Flowpass is used on the first Mac only (owner's decision, 2026-11-21). The second Mac keeps the installed hook, which never fires without a Flowpass MCP server; Flowpass is not connected there.
- Portfolio claims distinguish implementation evidence, customer statements, measured outcomes and individual contribution; internal sources stay separate from shareable artifacts.
- Temporary servers use the session-bound managed launcher. Container writable layers are removed only with the disposable label; volumes and unowned legacy resources remain preserved. Failed or uncertain cleanup retains evidence and receipts.
- UI workflow: global/dev-protocol now route menu, tab, information structure and navigation changes through design-workflow before implementation. Style reuse does not prove structure reuse; scoped UX decisions have their own evidence row.
- Use the official `agent.archived` plugin event, then wait for matching archived/closed state before invoking the existing resource guard with native session identity.
- Per-session OS file locks protect native/plugin overlap. Plugin source is canonical; runtime installation is machine-local and optional.
- Wiki binding explicitly excludes this tooling repository; knowledge remains in the repository.

## Open items & blockers
- The design-workflow copy shipped in the company marketplace plugin is maintained separately and has diverged from this source in both directions. Only the standard-deck judgment was carried over there, in a merge request that is open and waiting for that skill's maintainer; nothing else is synchronized. That repository's CI runs only on its main branch, so the merge request itself has no CI result.
- Second Mac, Codex: none of the 11 managed hooks has ever been trusted there, so the guards do not run in Codex on that Mac. Run `codex_hook_trust.py --apply` there before using Codex on it.
- When the work app re-registers its hooks, Codex's position-based trust keys shift and the shifted managed hooks stop running in Codex until `./bootstrap.sh` restores the order. `bootstrap --status` reports it as a hook manifest that needs an update.
- `hook-dev-resource-guard` test fails on a cold first run on the second Mac (dev server cwd reported as `unknown`) and passes when rerun at once. Suspected cause: the 300 ms `lsof` probe limit; not verified.
- The public design specification of the organisation's deck standard is now in this public repository (logo and internal figures excluded). The owner has not yet confirmed that this is acceptable; removing it would need a history rewrite.
- The team's `aidp-ppt-skill` is not registered here: it claims the same "AIDP 덱" request as `aidp-deck-standard` with a different engine. Decide which one owns that request before registering it.
- No UI workflow implementation blocker. Other machines require their normal pull/bootstrap; no remote-machine changes requested.
- No implementation blocker. Plugin runtime remains asynchronous; inspect persisted worker receipts for actual cleanup outcomes.

## Lessons
- Existing design tokens and a chosen tab count do not decide content grouping or layout. Check those before source edits; retrospective skill reading does not satisfy preflight.
- A Paseo archive response proves archival, not native SessionEnd execution. Verify lifecycle effects with disposable markers and a direct positive control.
