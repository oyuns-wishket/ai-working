#!/usr/bin/env bash
# AIDP 디자인 스킬 번들 점검 — 설치 상태와 실행 환경을 확인하고, 덱 빌드·QA 를 실제로 한 번 돌린다.
set -uo pipefail

ok=0; warn=0; fail=0
pass() { printf '  [OK]   %s\n' "$*"; ok=$((ok+1)); }
note() { printf '  [주의] %s\n' "$*"; warn=$((warn+1)); }
bad()  { printf '  [실패] %s\n' "$*"; fail=$((fail+1)); }

SKILLS=(design-workflow aidp-deck-standard dev-protocol systematic-debugging feature-flow)

echo "1. 스킬 설치"
found_any=0
for root in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  [ -d "$root" ] || continue
  for s in "${SKILLS[@]}"; do
    if [ -f "$root/$s/SKILL.md" ]; then
      found_any=1
      if [ -f "$root/$s/.aidp-design-bundle" ]; then pass "$root/$s"; else note "$root/$s 는 번들 판이 아닙니다(직접 설치본 또는 링크)"; fi
    else
      bad "$root/$s 없음"
    fi
  done
done
[ "$found_any" = 1 ] || bad "설치된 스킬이 없습니다. install.sh 를 실행하세요."

echo "2. 실행 환경"
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)'; then
  pass "python3 $(python3 -V 2>&1 | cut -d' ' -f2) (덱 빌더: 3.10+)"
else
  bad "python3 3.10+ 필요(덱 빌더)"
fi
if command -v node >/dev/null 2>&1; then
  major="$(node -p 'process.versions.node.split(".")[0]')"
  if [ "$major" -ge 18 ]; then pass "node $(node -v) (덱 QA·검증: 18+)"; else bad "node 18+ 필요(현재 $(node -v))"; fi
else
  bad "node 없음 — 덱 QA·화면 검증·디자인 보조 도구(npx)가 동작하지 않습니다"
fi
if command -v node >/dev/null 2>&1 && { node -e "require('playwright')" 2>/dev/null || [ -d "$(npm root -g 2>/dev/null)/playwright" ]; }; then
  pass "playwright 찾음"
else
  note "playwright 없음 — install.sh --with-playwright 로 설치하면 덱 QA 가 동작합니다"
fi
command -v git >/dev/null 2>&1 && pass "git" || note "git 없음 — dev-protocol 의 branch·worktree 절차를 쓸 수 없습니다"
if command -v tailscale >/dev/null 2>&1 || [ -x /Applications/Tailscale.app/Contents/MacOS/Tailscale ]; then
  pass "tailscale (HTML 결과물 공유용)"
else
  note "tailscale 없음 — HTML 결과물은 파일 경로로 전달합니다"
fi

echo "3. 전역 규칙"
for f in "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md"; do
  [ -f "$f" ] || continue
  grep -qF "AIDP-DESIGN-BUNDLE:BEGIN" "$f" && pass "$f 에 번들 블록 있음" || note "$f 에 번들 블록 없음(--no-rules 로 설치했거나 다른 규칙을 쓰는 경우)"
done

echo "4. 덱 빌드·QA 실제 실행"
DECK=""
for root in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  [ -f "$root/aidp-deck-standard/scripts/build_deck.py" ] && { DECK="$root/aidp-deck-standard"; break; }
done
if [ -z "$DECK" ]; then
  bad "aidp-deck-standard 를 찾지 못했습니다"
else
  tmp="$(mktemp -d)"
  if python3 "$DECK/scripts/build_deck.py" "$DECK/examples/sample-deck.json" -o "$tmp/sample.html" >/dev/null 2>"$tmp/build.err"; then
    pass "샘플 덱 생성 ($(du -h "$tmp/sample.html" | cut -f1))"
    if command -v node >/dev/null 2>&1; then
      node "$DECK/scripts/qa_deck.mjs" "$tmp/sample.html" >"$tmp/qa.json" 2>"$tmp/qa.err"; rc=$?
      case "$rc" in
        0) pass "덱 QA 통과" ;;
        3) note "덱 QA 건너뜀 — playwright 없음" ;;
        *) if grep -q "Executable doesn't exist" "$tmp/qa.err"; then
             bad "Chromium 이 없습니다 — npx playwright install chromium 을 실행하세요"
           else
             bad "덱 QA 실패(종료 코드 $rc): $(head -c 600 "$tmp/qa.json"; head -c 400 "$tmp/qa.err")"
           fi ;;
      esac
    fi
  else
    bad "샘플 덱 생성 실패: $(head -c 400 "$tmp/build.err")"
  fi
  rm -rf "$tmp"
fi

echo
echo "결과: OK $ok · 주의 $warn · 실패 $fail"
[ "$fail" = 0 ]
