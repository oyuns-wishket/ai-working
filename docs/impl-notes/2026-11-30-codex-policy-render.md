# 2026-11-30 Codex global policy as a generated file

## Goal and confirmed decisions
- Let the Flowpass Codex installer update its own block in `~/.codex/AGENTS.md` without writing into this public
  repository.
- Before this change `~/.codex/AGENTS.md` was a symlink to `global/CLAUDE.md`. The Flowpass Codex bootstrap
  (`/api/bootstrap?client=codex`) rewrites that file with an appended `<!-- flowpass:start … flowpass:end -->` block.
  Through the symlink, a Flowpass update would have added that block to the canonical public rule file.
- Decision: bootstrap generates `~/.codex/AGENTS.md` as a real file. The first block holds `global/CLAUDE.md`
  verbatim. Everything outside that block belongs to other installers and is kept.

## Request and approvals
- User (2026-11-30): "결정할거는 너추천대로 해결해줘 ai-working도 플로우팻에 맞게 최신화 하면 될듯". This approves the
  recommendation from the previous turn: update the Codex Flowpass install, and change ai-working so the update does
  not write into the public canonical file.
- Force push for public-history scrubbing is a standing approval from the owner (lease plus bundle backup).

## Changes
- `scripts/render_instructions.py`: writes the managed block `<!-- BEGIN AI-WORKING GLOBAL (auto · … sha256:<16>) -->`
  … `<!-- END AI-WORKING GLOBAL (auto) -->` first, then keeps the rest of the file. A symlink at the target is
  replaced by a real file with `os.replace` (the link destination is never written). `check` reports `same` when
  the block is first, exact and unique; content outside the block is not judged.
- `bootstrap.sh`: a manifest link with `"type": "render"` goes through `do_render`. It supports `--dry-run`
  and `--status`, and backs up the previous target as `*.pre-render` with `cp -P`, so a symlink is backed up as a
  link.
- `manifest.json`: the `~/.codex/AGENTS.md` entry is `render`.
- `global/CLAUDE.md`, `skills/agent-environment/**`, `docs/rule-unification-history.md`: describe the generated
  file and say that it must not be symlinked back.
- Tests: bootstrap now asserts a real file containing the canonical body. A new test appends a Flowpass-style block
  and checks: `--status` passes, a rerun changes nothing, a stale managed block is replaced in place, the other block
  survives exactly once, and `global/CLAUDE.md` is unchanged. A session-context test covers finding the checkout
  through skill links when the policy file is no longer a symlink (the hook already tried those links second).
- Public-history scrub: `skills/agent-bot-setup/references/development-mode.md` (commit `51c1615`, 2026-11-03)
  named a customer host. That term had failed `public-safety` on every push since then. The phrase became
  "a development agent on the customer's data-collector instance", and the 8 commits from `51c1615` to the old
  `bd75fbc` were rewritten. A bundle backup was taken first.

## Rationale and rejected alternatives
- *Keep the symlink and point Flowpass at another Codex home* (`CODEX_HOME`): Codex reads its global file only from
  the active home, so the Flowpass block would not load in normal sessions.
- *Strip the Flowpass block from `global/CLAUDE.md` after each Flowpass update*: Flowpass updates itself from a Codex
  SessionStart hook in the background, so the public file would drift between bootstrap runs.
- *Put the canonical rules in `developer_instructions` in `config.toml`*: this splits one policy across two
  mechanisms and grows the config file every session. A generated `AGENTS.md` keeps Codex's normal loading.
- *Compare the whole file in `check`*: rejected. Another installer's whitespace would show as drift on every
  status run.

## Deviations
- ⚠️ DEVIATION: the history scrub was not part of the request. It was required because `public-safety` blocked any
  publication. Response: smallest wording change, the same commit messages, a bundle backup, and a lease-protected
  force push. Review: done by me, under the standing force-push approval.

## Verification
- `node --test tests/*.test.mjs` → 93 pass, 0 fail.
- `python3 -m unittest discover -s tests -p 'test_*.py'` → 96 OK.
- `python3 scripts/validate_skills.py` → 25 skills passed.
- `python3 scripts/public_audit.py --history` → pass after the scrub. Results of the live install and CI are in the
  follow-up section.

## Live install on the first Mac (2026-11-30)
- `render_instructions.py global/CLAUDE.md ~/.codex/AGENTS.md apply`: the symlink became a generated file. The
  previous link was backed up under `~/.claude/backups/ai-working-<ts>/.codex/`. Only this target was applied,
  because a full bootstrap would also have installed another session's uncommitted hook change.
- The Flowpass Codex installer moved from 1.7.0 to 1.9.23 and reported `연결 확인 성공`. Afterwards `global/CLAUDE.md`
  is unchanged, `~/.codex/AGENTS.md` has one Flowpass block after the managed block, and `--status` reports
  `= 생성됨`.
- The Flowpass installer also adds a Codex `SessionStart` record (`codex-session-start.sh`, background self-update).
  `--status` then reported the Codex hook manifest as stale and a rerun would have rewritten it. Records are now
  compared per event as a set, so the existing order and another installer's records count as current. A bootstrap
  test covers this.

## Follow-ups
- Other Macs: after `git pull` (history was rewritten, so use `git fetch && git reset --keep origin/main` on a clean
  checkout), run `./bootstrap.sh`. The symlink becomes a generated file.
- After editing `global/CLAUDE.md`, run `./bootstrap.sh` so Codex sees the change. `--status` reports
  `생성본 갱신 필요` until then. Claude reads the file directly through its import.
