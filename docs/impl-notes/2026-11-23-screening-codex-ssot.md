# Screening skills: shared entrypoints and native invocation adapter

## Gate evidence
- Request: apply SSOT and make both existing screening workflows callable in Codex.
- Authorized: local shared skills, native hook adapter, explicit machine-local source registration and runtime verification. No publication or changes to evaluation criteria.
- No further interview required. Logic/integration only; no UI or report design change.

## Issue tracking
- Skipped: local tool integration; domain source has no remote tracker. Completion is verified local installation.

## Plan
1. Add two shared entrypoints and one generic adapter. Resolve private domain bundles from machine-local configuration; never publish criteria or applicant material.
2. Keep existing engine/skills authoritative. Native Pre/Post hooks enforce step order and record successful canonical instruction delivery, including a per-call receipt. Never fake Claude Skill events or disable hook checks.
3. Install through canonical bootstrap, inspect/apply exact native hook trust, then verify discovery and actual Codex shell hook lifecycle with synthetic examples.
4. Validate shared skills, bootstrap/hook suites and public audit; preserve other work.

## Decisions
- Personal synchronization repository edited in place (allowed exception); pre-existing dirty files are preserved. Domain source is read-only because its current uncommitted criteria must remain intact.
- Private source directories are explicitly registered locally. Both agent homes link the same public skill directories.
- Existing plugin remains available to Claude. Shared entrypoints use the same engine and criteria through a provider-neutral command adapter.
- Source wiki confirms code/hook ownership and fail-closed behavior; local source has newer criteria than wiki. Unrelated provisional/contested wiki entries were excluded.

## Verification
- Adapter unit tests: 16 passed; canonical instruction loading: all 7 resume and 6 task steps verified.
- Existing domain engine tests: 98 resume and 122 task tests passed without source changes.
- Shared Python suite: 96 passed. Node suite: 91 passed on final run; the first run had one unrelated cleanup-lock concurrency failure, isolated rerun and full rerun both passed without code changes.
- Skills validator: 28 passed. Shell syntax and diff whitespace checks passed.
- Bootstrap: 87 checks normal. Both entrypoint directories resolve to the same canonical sources in both homes.
- Codex native trust: all 4 new hook definitions trusted; unrelated untrusted UI definitions preserved.
- Public audit: blocked by pre-existing local-denylist finding in agent-bot development-mode documentation and its history. No publication performed.
- Fresh Codex native runtime smoke passed for both kinds: missing-invocation record rejected, intake instruction delivered, intake record accepted, next canonical step delivered (requirements/check-requirements and task/check-task), then clean abort. Persisted ledgers contain two native Post receipts per kind and no active test runs.
- No real candidate evaluation, full model-driven report generation or native batch-subagent execution was performed; existing engine tests cover unchanged deterministic rules. Claude shares the installed source and hook contract; its interactive smoke was not rerun.
- Independent review: no remaining high-severity findings after default state isolation; all 16 adapter tests passed.
- Wiki retrieval outcome: used (installation runbook informed preserving canonical criteria and fail-closed invocation evidence).

## Deviations
- Adapter run state is separate from legacy Claude plugin state to avoid duplicate Stop-hook intervention. Existing records are preserved.
- Initial native smoke used environment overrides visible to hooks but stripped by shell tools. Corrected the test launch to inherit with a strict allowlist of test-state variables; no runtime checks bypassed.
- Independent review found and corrected flow-name/skill-directory mapping, task CLI helper naming, receipt-only delivery acceptance and concurrent invocation binding. Regression tests cover each.
