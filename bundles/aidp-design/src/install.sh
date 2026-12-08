#!/usr/bin/env bash
# AIDP 디자인 스킬 번들 설치
#   ./install.sh                  Claude Code + Codex 에 설치(있는 쪽만), 전역 규칙 블록 추가
#   ./install.sh --no-rules       전역 규칙 파일은 건드리지 않음
#   ./install.sh --with-playwright  덱 QA·화면 검증용 Playwright + Chromium 도 설치(npm -g)
#   ./install.sh --dry-run        무엇을 할지만 출력
#   ./install.sh --uninstall      번들이 설치한 스킬과 규칙 블록 제거
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="$HOME/.aidp-design-bundle"
MARK_BEGIN="<!-- AIDP-DESIGN-BUNDLE:BEGIN -->"
MARK_END="<!-- AIDP-DESIGN-BUNDLE:END -->"
STAMP="$(date +%Y%m%d-%H%M%S)"
RULES=1; PW=0; DRY=0; UNINSTALL=0

for a in "$@"; do
  case "$a" in
    --no-rules) RULES=0 ;;
    --with-playwright) PW=1 ;;
    --dry-run) DRY=1 ;;
    --uninstall) UNINSTALL=1 ;;
    -h|--help) sed -n 2,8p "$0"; exit 0 ;;
    *) echo "알 수 없는 옵션: $a" >&2; exit 2 ;;
  esac
done

run() { if [ "$DRY" = 1 ]; then echo "  [dry-run] $*"; else "$@"; fi; }
say() { printf '%s\n' "$*"; }

SKILLS=()
for d in "$HERE"/skills/*/; do SKILLS+=("$(basename "$d")"); done

# 설치 대상: Claude Code(~/.claude/skills), Codex(~/.agents/skills). 앱이 있는 쪽만.
TARGETS=()
if [ -d "$HOME/.claude" ] || command -v claude >/dev/null 2>&1; then TARGETS+=("$HOME/.claude/skills"); fi
if [ -d "$HOME/.codex" ] || command -v codex >/dev/null 2>&1; then TARGETS+=("$HOME/.agents/skills"); fi
if [ "${#TARGETS[@]}" = 0 ]; then
  say "Claude Code 나 Codex 가 보이지 않아 ~/.claude/skills 에 설치합니다."
  TARGETS=("$HOME/.claude/skills")
fi

RULE_FILES=()
[ -d "$HOME/.claude" ] && RULE_FILES+=("$HOME/.claude/CLAUDE.md")
[ -d "$HOME/.codex" ] && RULE_FILES+=("$HOME/.codex/AGENTS.md")

strip_block() {  # 파일에서 번들 규칙 블록만 제거
  python3 - "$1" "$MARK_BEGIN" "$MARK_END" <<'PY'
import sys, re
p, b, e = sys.argv[1:]
t = open(p, encoding="utf-8").read()
t2 = re.sub(r"\n*" + re.escape(b) + r".*?" + re.escape(e) + r"\n?", "\n", t, flags=re.S)
open(p, "w", encoding="utf-8").write(t2.rstrip("\n") + ("\n" if t2.strip() else ""))
PY
}

if [ "$UNINSTALL" = 1 ]; then
  for t in "${TARGETS[@]}"; do
    for s in "${SKILLS[@]}"; do
      if [ -f "$t/$s/.aidp-design-bundle" ]; then say "제거: $t/$s"; run rm -rf "$t/$s"; fi
    done
  done
  for f in "${RULE_FILES[@]}"; do
    if [ -f "$f" ] && grep -qF "$MARK_BEGIN" "$f"; then say "규칙 블록 제거: $f"; [ "$DRY" = 1 ] || strip_block "$f"; fi
  done
  say "백업(~/.aidp-design-bundle/backup)은 남겨 두었습니다."
  exit 0
fi

say "AIDP 디자인 스킬 번들 $(python3 -c "import json;print(json.load(open('$HERE/BUNDLE.json'))['version'])" 2>/dev/null || echo '')"
say "스킬: ${SKILLS[*]}"
run mkdir -p "$HOME_DIR/templates" "$HOME_DIR/backup"

for t in "${TARGETS[@]}"; do
  say "설치 위치: $t"
  run mkdir -p "$t"
  for s in "${SKILLS[@]}"; do
    dest="$t/$s"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      if [ -f "$dest/.aidp-design-bundle" ] && [ ! -L "$dest" ]; then
        run rm -rf "$dest"            # 이전 번들 판 → 교체
      else
        parent="$(basename "$(dirname "$t")")"; bk="$HOME_DIR/backup/$STAMP/${parent#.}-$s"
        say "  기존 $s 를 백업합니다 → $bk"
        run mkdir -p "$(dirname "$bk")"; run mv "$dest" "$bk"
      fi
    fi
    run cp -R "$HERE/skills/$s" "$dest"
    [ "$DRY" = 1 ] || cp "$HERE/BUNDLE.json" "$dest/.aidp-design-bundle"
    say "  + $s"
  done
done

run cp "$HERE/templates/HANDOFF.md" "$HOME_DIR/templates/HANDOFF.md"
run cp "$HERE/BUNDLE.json" "$HERE/doctor.sh" "$HERE/rules-snippet.md" "$HOME_DIR/"

if [ "$RULES" = 1 ]; then
  for f in "${RULE_FILES[@]}"; do
    say "전역 규칙에 번들 블록 추가: $f"
    [ "$DRY" = 1 ] && continue
    touch "$f"
    cp "$f" "$HOME_DIR/backup/$(basename "$(dirname "$f")")-$(basename "$f").$STAMP"
    if grep -qF "$MARK_BEGIN" "$f"; then strip_block "$f"; fi
    { [ -s "$f" ] && printf '\n'; printf '%s\n' "$MARK_BEGIN"; cat "$HERE/rules-snippet.md"; printf '%s\n' "$MARK_END"; } >> "$f"
  done
else
  say "--no-rules: 전역 규칙 파일은 건드리지 않았습니다. 필요하면 rules-snippet.md 내용을 직접 붙이세요."
fi

if [ "$PW" = 1 ]; then
  command -v npm >/dev/null 2>&1 || { say "npm 이 없어 Playwright 설치를 건너뜁니다. Node 18+ 를 먼저 설치하세요."; PW=0; }
  if [ "$PW" = 1 ]; then
    say "Playwright 설치(npm -g) + Chromium 다운로드"
    run npm install -g playwright
    run npx --yes playwright install chromium
  fi
fi

say ""
say "설치 완료. 점검: bash ~/.aidp-design-bundle/doctor.sh"
say "Claude Code·Codex 를 새 세션으로 다시 열어야 스킬이 보입니다."
