#!/usr/bin/env bash
# AIDP 디자인 스킬 번들 빌더 — 이 저장소의 스킬을 복사해 동료에게 줄 폴더와 zip 을 만든다.
# 원본은 수정하지 않는다. 결과는 dist/ 에 쓰고(Git 제외) 같은 판 이름이면 덮어쓴다.
#   bundles/aidp-design/build.sh              오늘 날짜를 판 이름으로 빌드
#   BUNDLE_VERSION=2026.12.08 .../build.sh    판 이름 지정
#   OUT_DIR=/some/dir .../build.sh            결과 위치 지정
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
STAMP="${BUNDLE_VERSION:-$(date +%Y.%m.%d)}"
NAME="aidp-design-bundle"
DIST="${OUT_DIR:-$HERE/dist}"
OUT="$DIST/$NAME"
SKILLS=(design-workflow aidp-deck-standard dev-protocol systematic-debugging feature-flow)

# 덱 스킬의 로고·글꼴은 Git 에 없는 장비 로컬 자산이다. 받는 사람이 바로 쓰도록 번들에는 넣는다.
python3 "$REPO/skills/aidp-deck-standard/scripts/setup_assets.py" >/dev/null || {
  echo "덱 스킬의 로컬 자산이 준비되지 않았다: python3 skills/aidp-deck-standard/scripts/setup_assets.py --help" >&2; exit 1; }

rm -rf "$OUT"
mkdir -p "$OUT/skills" "$OUT/templates"
for name in "${SKILLS[@]}"; do
  src="$REPO/skills/$name"
  [ -f "$src/SKILL.md" ] || { echo "원본 없음: skills/$name" >&2; exit 1; }
  rsync -a --exclude '__pycache__' --exclude '.DS_Store' --exclude 'node_modules' --exclude '*.pyc' \
    --exclude '/tests' "$src/" "$OUT/skills/$name/"
done
cp "$REPO/templates/HANDOFF.md" "$OUT/templates/HANDOFF.md"
cp "$HERE/src/README.md" "$HERE/src/install.sh" "$HERE/src/doctor.sh" "$HERE/src/rules-snippet.md" "$OUT/"

# 출처·판 기록
python3 - "$OUT" "$STAMP" "$REPO" "${SKILLS[@]}" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
out, stamp, repo, skills = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]
paths = [f"skills/{s}" for s in skills] + ["templates/HANDOFF.md", "bundles/aidp-design"]
def git(*args):
    return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()
try:
    source = {"commit": git("rev-parse", "--short", "HEAD"), "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
              "dirty": bool(git("status", "--porcelain", "--", *paths))}
except Exception:
    source = {"commit": "unknown"}
files = {str(f.relative_to(out)): hashlib.sha256(f.read_bytes()).hexdigest()[:16]
         for f in sorted((out / "skills").rglob("*")) if f.is_file()}
meta = {"bundle": "aidp-design-bundle", "version": stamp, "skills": sorted(skills),
        "sources": {"ai-working": source}, "files": files}
(out / "BUNDLE.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
PY

chmod +x "$OUT/install.sh" "$OUT/doctor.sh"
( cd "$DIST" && rm -f "$NAME-$STAMP.zip" && zip -qr "$NAME-$STAMP.zip" "$NAME" -x '*.DS_Store' )
echo "완료: $DIST/$NAME-$STAMP.zip ($(du -h "$DIST/$NAME-$STAMP.zip" | cut -f1))"
