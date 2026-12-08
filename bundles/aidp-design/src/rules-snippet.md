## AIDP 디자인 스킬 번들

이 장비에는 AIDP 디자인 스킬 번들(`design-workflow`, `aidp-deck-standard`, `dev-protocol`, `systematic-debugging`, `feature-flow`)이 설치돼 있다. 번들 정보는 `~/.aidp-design-bundle/BUNDLE.json`에 있다.

- 화면·메뉴·탭·정보 구조·배치·스타일을 바꾸는 작업, 대시보드·차트·랜딩, 단독 덱·시각 리포트는 계획을 확정하거나 소스를 처음 고치기 전에 `design-workflow`를 읽고 적용한다. 로직만 바꾸는 작업이나 결과가 이미 확정된 단순 치환은 한 줄 근거를 남기고 건너뛴다.
- AIDP 덱·KPI 덱 디자인을 요청받으면 `aidp-deck-standard`를 쓴다. 이 스킬은 시작할 때 `design-workflow`를 함께 부른다. 값(색·글꼴·컴포넌트)은 덱 스킬이 정하고, 절차(모드 판정·검증·전달)는 `design-workflow`가 정한다.
- 구현·설계 작업에는 `dev-protocol`을, 원인을 모르는 오류에는 `systematic-debugging`을, Git·Supabase·Vercel을 함께 쓰는 프로젝트에는 `feature-flow`를 적용한다.
- 시각 방향이 새로 필요하면 방향이 서로 다른 시안 세 개를 추천과 함께 보여 주고 사용자가 고르게 한다. 시안 라운드와 승인 단계는 `design-workflow`가 정한다.

### 원작성자 환경에만 있는 것

번들 스킬 본문에는 원작성자 장비에만 있는 도구 이름이 남아 있다. 이 장비에서는 아래처럼 처리한다.

| 스킬 본문의 언급 | 이 장비에서 할 일 |
|---|---|
| `knowns`, `project-wiki-context`, wiki closeout | 설치돼 있지 않으면 해당 단계를 건너뛰고 "wiki 미연결"로 보고한다. blocker로 남기지 않는다. |
| `ai-working templates/HANDOFF.md` | `~/.aidp-design-bundle/templates/HANDOFF.md`를 쓴다. |
| `~/.claude/hooks/managed-server.py`, `TEMP_SERVER` hook | 없으면 dev server를 직접 띄우고 PID·포트를 기록한 뒤, 작업이 끝나면 직접 종료한다. |
| `scripts/task_metrics.py`, `docs/task-metrics.md`, `docs/hook-behavior.md` | 없으면 작업별 측정을 건너뛴다. |
| `video-exp`(마스코트 설명 영상) | 번들에 없다. 요청을 받으면 설치돼 있지 않다고 알린다. |
| `decks:make-ppt`, `aidp-document-standard` | wishket-tools 플러그인에 있다. 설치돼 있지 않으면 그 사실을 알린다. |
| HTML 결과물 공유(Tailscale 주소) | Tailscale을 쓰면 `tailscale ip -4` 주소로 공유한다. 쓰지 않으면 HTML 파일 경로를 알리고, 사용자 기기에서 열 수 있는 전달 방법을 묻는다. |

번들로 설치한 스킬 파일은 고치지 않는다. 고칠 점을 찾으면 재현 사례와 수정안을 번들 배포자에게 보낸다. 새 판을 받으면 `install.sh`로 다시 설치한다.
