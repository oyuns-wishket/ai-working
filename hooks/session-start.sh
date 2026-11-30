#!/bin/sh
hook_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
. "$hook_dir/lib.sh"
payload="$(cat)"
cwd="$(printf '%s' "$payload" | jq -r '.cwd // empty' 2>/dev/null)"
[ -n "$cwd" ] && cd "$cwd" 2>/dev/null
out=""
# Rule 3 — open issues (read-only)
if [ "${AI_WORKING_STARTUP_ISSUES:-0}" = 1 ] && in_git_repo && has_gh_remote; then
  issues="$(run_guarded 6 gh issue list --state open --limit 10 2>/dev/null)"
  [ -n "$issues" ] && out="$out
[열린 이슈]
$issues"
fi
# handoff — read-only inject (자동 git pull 제거: 세션시작 훅이 작업트리를 건드리면 안 됨.
# 동기화는 사용자가 명시적으로 git pull. 여기선 현재 HANDOFF.md만 읽어 주입.)
if in_git_repo; then
  hf="$(git rev-parse --show-toplevel 2>/dev/null)/docs/handoff/HANDOFF.md"
  if [ -f "$hf" ]; then
    handoff=""
    if command -v node >/dev/null 2>&1 && [ -f "$hook_dir/handoff-context.mjs" ]; then
      handoff="$(run_guarded 3 node "$hook_dir/handoff-context.mjs" "$hf")"
    fi
    [ -n "$handoff" ] || handoff="[인계 생략] source: docs/handoff/HANDOFF.md — bounded reader unavailable; read relevant sections on demand."
    out="$out
$handoff"
    # Wiki candidates waiting for a production closeout: count only, so a backlog that
    # knowns never drained (206 bullets in one project on 2026-10-19) is visible each session.
    pending_wiki="$(awk '/^## Wiki candidates/{s=1;next} s&&/^## /{s=0} s&&/^- /{n++} END{if(n>=10)print n}' "$hf" 2>/dev/null)"
    [ -n "$pending_wiki" ] && out="$out
[wiki 후보 적체 ${pending_wiki}건] HANDOFF '## Wiki candidates'가 운영 배포 closeout(knowns)을 기다린다. 다음 운영 배포 검증 뒤 dev-protocol §5.6에서 묶어 처리하고 반영분은 제거한다."
  else
    out="$out
[인계 없음] docs/handoff/HANDOFF.md 없음 — 첫 비단순 작업 종료 시 dev-protocol §5.5가 ai-working templates/HANDOFF.md로 생성한다."
  fi
  # wiki registry — one read-only line when this repo has no knowledge connection.
  # Silent when the resolver or a machine-local registry is absent (other machines, fixtures).
  resolver="$HOME/.claude/skills/project-wiki-context/scripts/wiki_context.py"
  feedback="$HOME/.claude/skills/project-wiki-context/scripts/retrieval_feedback.py"
  if [ "${AI_WORKING_STARTUP_WIKI:-1}" = 1 ] && [ -f "$resolver" ] && command -v python3 >/dev/null 2>&1; then
    doctor_json="$(run_guarded 3 python3 "$resolver" doctor --project "$PWD")"
    wiki="$(printf '%s' "$doctor_json" | jq -r 'select(.mode=="repo-only" and .reason=="registry entry not found") | "[wiki 미연결] remote \((.normalized_remotes[0] // "없음")) 는 knowledge registry에 없어 wiki 지식 없이 repo-only로 진행한다. 연결: 개인 repo는 wiki .system/scripts/connect_project_wiki.py --personal --slug <slug> (dry-run 후 승인 시 --apply); 업무 repo는 registry에 common-only 항목을 먼저 추가하면 knowns 첫 저장 시 connect를 제안한다."' 2>/dev/null)"
    [ -n "$wiki" ] && out="$out
$wiki"
    # Connected: name the bounded retrieval step so the first non-trivial task starts from wiki context.
    connected="$(printf '%s' "$doctor_json" | jq -r 'select(.mode=="wiki-bounded") | "[wiki 연결] \(.project.id) [\(.project.connection_status)] — 첫 비단순 작업 전에 project-wiki-context route --query <과제>로 관련 정본만 받아 읽고, 검증 뒤 trace를 마감한다."' 2>/dev/null)"
    [ -n "$connected" ] && out="$out
$connected"
    # Connected but degraded: one summary line, counts only (no document paths in the session context).
    degraded="$(printf '%s' "$doctor_json" | jq -r 'select(.mode=="wiki-bounded" and .knowledge_health.status=="degraded") | "[wiki 상태] \([(if (.knowledge_health.rejected_count // ((.rejected // []) | length)) > 0 then "정본 \(.knowledge_health.rejected_count // ((.rejected // []) | length))건 제외 (\([(.knowledge_health.rejected_reasons // {}) | to_entries[] | "\(.key) \(.value)"] | join(" · ")))" else empty end), (if (.knowledge_health.stale_count // 0) > 0 then "검토기한 지남 \(.knowledge_health.stale_count)건(표시 후 제공)" else empty end)] | join(" · ")) — 위키 점검(lint) 권장"' 2>/dev/null)"
    [ -n "$degraded" ] && out="$out
$degraded"
    # Unclosed retrieval traces from the last 14 days (machine-local state, no project or query content).
    if [ -f "$feedback" ]; then
      pending="$(run_guarded 3 python3 "$feedback" report --kind development --since-days 14 | jq -r 'select((.outcomes.unreported // 0) >= 1) | "[wiki 피드백 미마감 \(.outcomes.unreported)건] 검증 후 마감: python3 ~/.claude/skills/project-wiki-context/scripts/retrieval_feedback.py feedback --trace-id <route가 반환한 trace_id> --outcome used|not_used|missing|unknown (used/missing은 --evidence-kind·--evidence-ref 필수)"' 2>/dev/null)"
      [ -n "$pending" ] && out="$out
$pending"
    fi
  fi
fi
# Rule 9 — disk guard (하루 1회만 du; 매 세션 전체 재귀스캔 비용 제거)
dstamp="$HOME/.claude/.disk-stamp"
if [ "${AI_WORKING_STARTUP_DISK:-0}" = 1 ] && { [ ! -f "$dstamp" ] || [ -n "$(find "$dstamp" -mtime +1 2>/dev/null)" ]; }; then
  : > "$dstamp"
  big="$(run_guarded 5 du -sg "$HOME/.claude/projects" 2>/dev/null | awk '$1>=14{print}')"
  [ -n "$big" ] && out="$out
[디스크] ~/.claude/projects 14GB+ — 정리 후보 검토 권장(큰 .jsonl/안 쓰는 서버·도커). 삭제는 확인 후."
fi
[ -n "$out" ] && jq -n --arg c "$out" '{hookSpecificOutput:{hookEventName:"SessionStart",additionalContext:$c}}'
exit 0
