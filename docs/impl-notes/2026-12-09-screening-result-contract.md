# Resume screening: result contract follows the bundle (2026-12-09)

## Goal
The private resume-screening bundle changed its criteria (bundle 0.5.1, criteria `2026-12-09.8`): project-lead experience can support the minimum execution score, business-domain and business experience add a separate bonus to the competency total, and a provisional score can be accepted when the confirmed parts already clear every floor. The owner asked to reflect this in the SSOT.

## Gate evidence
- Request: "오키 ssot에도 반영해줘" after the bundle change was reported and accepted.
- Authorized: the public shared entrypoint, its history, README link, commit and push of this repository (personal sync repository, direct main push is the documented exception).
- Not in scope: copying criteria numbers into the public repository (private hiring criteria stay in the local domain repository and are reached through the machine-local registry), the task-screening bundle.

## What changed
- `skills/fde-screening/SKILL.md` result contract. It said a failed applicant is reported as a single `<folder>: 불합격` line. The bundle has produced a fail report with reasons since 2026-11-23, and now each result line carries the score split (competency + bonus) and provisional notes. The entrypoint now passes the bundle's report path and result lines through unchanged, adds the total column to batch tables, and points to `doctor`'s `criteria_version` instead of restating numbers.
- No adapter code change. The adapter loads the registered bundle's `policy.json`, rubric and step instructions at run time, so the new step fields (`project_lead`, `domains`) and scoring reach both agents without an SSOT copy.

## Verification
- Adapter tests: 16 passed.
- `screening.py resume doctor`: source = registered local bundle, version 0.5.1, criteria `2026-12-09.8`.
- Codex native run (`codex exec -s workspace-write --add-dir ~/.local/state/ai-working`, `$fde-screening <synthetic applicant A>`): every step went through the adapter and native hooks; verdict pass, result line `역량 총점 83.5 (역량 77.5/100 + 도메인 가산 6) · … · PM·PL 경험 충족`. The new fields reached Codex without an SSOT change.
- The same run under Codex's default read-only `exec` sandbox stopped at `start` because the adapter state directory was not writable. It did not fall back to direct evaluation (expected). The PDF step could not launch Chrome inside the workspace-write sandbox; the HTML report was produced. Both are sandbox limits, not adapter faults.
- `python3 scripts/public_audit.py --history`: passed (329 files + full history). `scripts/validate_skills.py`: 30 skills passed. `node --test tests/hook-screening-harness.test.mjs`: 2 passed.

## Decisions
- Criteria, weights and the bonus values are deliberately absent here. Writing them would create a second, public, drifting copy of private hiring criteria.

## Deviation
- None.
