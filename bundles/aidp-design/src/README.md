# AIDP 디자인 스킬 번들

Claude Code와 Codex에서 AIDP 디자인 작업 흐름을 그대로 쓰기 위한 묶음입니다. 압축을 풀고 `install.sh` 한 번이면 설치됩니다.

## 들어 있는 것

| 스킬 | 하는 일 | 왜 함께 들어 있나 |
|---|---|---|
| `design-workflow` | 화면·메뉴·대시보드·랜딩·덱 작업의 모드 판정, 시안 3개, 구현, 검증, 전달 절차 | 이 번들의 중심 |
| `aidp-deck-standard` | AIDP 덱 디자인(KPI 덱 표준)으로 단일 HTML 덱을 생성하고 QA | 시작할 때 `design-workflow`를 부른다 |
| `dev-protocol` | 요구 인터뷰, 구현 노트, 검증, 완료 보고, HANDOFF | `design-workflow`가 구현·인계 단계를 이 스킬에 맡긴다 |
| `systematic-debugging` | 원인을 모르는 오류를 증거로 좁혀 고친다 | `dev-protocol`이 부른다 |
| `feature-flow` | Git·Supabase·Vercel 프로젝트의 branch·Preview DB·Preview 배포 | `design-workflow`가 해당 스택에서 부른다 |

이 밖에 `templates/HANDOFF.md`(인계 문서 틀)와 `rules-snippet.md`(전역 규칙 블록)이 있습니다.

## 설치

```bash
unzip aidp-design-bundle-*.zip
cd aidp-design-bundle
./install.sh --with-playwright   # Playwright 가 이미 있으면 --with-playwright 생략
bash ~/.aidp-design-bundle/doctor.sh
```

- 설치 위치: Claude Code는 `~/.claude/skills/`, Codex는 `~/.agents/skills/`입니다. 설치된 앱 쪽에만 넣습니다.
- 같은 이름의 스킬이 이미 있으면 `~/.aidp-design-bundle/backup/`으로 옮긴 뒤 설치합니다. 지우지 않습니다.
- 전역 규칙(`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`) 끝에 표시 주석으로 감싼 블록 하나를 추가합니다. 기존 내용은 그대로 두고 백업도 남깁니다. 규칙 파일을 건드리지 않으려면 `--no-rules`를 쓰세요.
- 설치한 뒤에는 Claude Code·Codex를 **새 세션으로** 열어야 스킬이 보입니다.

| 옵션 | 뜻 |
|---|---|
| `--dry-run` | 할 일만 출력 |
| `--no-rules` | 전역 규칙 파일을 건드리지 않음 |
| `--with-playwright` | `npm -g playwright` + Chromium 설치 |
| `--uninstall` | 번들이 설치한 스킬과 규칙 블록 제거(백업은 보존) |

## 필요한 것

| 도구 | 용도 | 없으면 |
|---|---|---|
| Python 3.10+ | 덱 빌더 | 덱 생성 불가 |
| Node 18+ | 덱 QA, 화면 검증, 디자인 보조 도구(`npx impeccable`, `npx skills`) | QA·검증을 건너뛰고 미실행으로 보고 |
| Playwright + Chromium | 덱 QA, 브라우저 검증 | 위와 같음 |
| git | branch·worktree 격리 | 격리 없이 진행할 수 없음 |
| Tailscale(선택) | HTML 결과물을 다른 기기에서 열기 | HTML 파일 경로로 전달 |

디자인 보조 스킬(Taste Skill, Impeccable)은 번들에 넣지 않았습니다. `design-workflow`가 작업할 때 프로젝트마다 계획을 먼저 보여 주고, 승인을 받은 뒤 그 프로젝트에만 설치합니다.

## 써 보기

```
이 대시보드 화면 필터 영역을 정리해 줘          → design-workflow 판정 → 시안 3개 → 구현·검증
AIDP 덱으로 3분기 실적 보고 덱 만들어 줘         → aidp-deck-standard + design-workflow
이 랜딩 페이지 디자인 문제만 봐 줘(audit)         → 읽기 전용 진단만, 수정 없음
```

## 원작성자 환경과 다른 점

스킬 본문에는 원작성자 장비에만 있는 도구(`knowns` wiki closeout, `project-wiki-context`, `managed-server.py` hook, `task_metrics.py`, `video-exp`)가 언급됩니다. 이 번들에는 들어 있지 않고, 없으면 그 단계를 건너뛰도록 `rules-snippet.md`가 에이전트에게 알려 줍니다. 핵심 흐름(판정 → 시안 → 구현 → 검증 → 전달)은 이것들 없이 동작합니다.

`aidp-deck-standard`가 언급하는 `aidp-document-standard`(A4 제안서·보고서)와 `decks:make-ppt`(자유 스타일 덱)는 사내 wishket-tools 플러그인에 있습니다. 그 문서들이 필요하면 플러그인을 따로 설치하세요.

## 업데이트·문의

- 판 정보와 원본 commit은 `BUNDLE.json`에 있습니다.
- 새 판을 받으면 다시 `./install.sh`를 실행하면 됩니다. 번들로 설치한 스킬은 교체되고, 직접 설치한 스킬은 백업됩니다.
- 번들로 설치한 스킬 파일은 직접 고치지 마세요. 다음 판을 설치하면 덮어써집니다. 고칠 점은 재현 사례와 함께 배포자에게 보내 주세요.
