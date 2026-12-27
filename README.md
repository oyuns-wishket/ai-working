# ai-working

Claude Code와 Codex가 같은 글로벌 규칙, 스킬, hook, workspace 기본값을 읽는 공개 AI SSOT다. 이 저장소 하나가 정본이며 별도 overlay 저장소를 결합하지 않는다.

## 원칙

- 글로벌 에이전트 규칙은 `global/CLAUDE.md`에 쓴다.
- 재사용할 절차는 `skills/<name>/SKILL.md`에 쓴다.
- 공통 hook은 `hooks/`, workspace 기본값은 `workspaces/`에 쓴다.
- `~/.claude`, `~/.codex`, `~/.agents`의 설치 결과를 정본처럼 직접 수정하지 않는다.
- 개발 과정에서 새 규칙이나 스킬이 필요해지면 같은 작업에서 이 저장소를 갱신하고 검증한다.
- 비밀번호, token, 고객 식별자, 내부 URL, 개인 연락처 같은 민감 정보는 커밋하지 않는다. 해당 값은 프로젝트가 승인한 secret store나 machine-local 설정에 둔다.

## 설치

AI 작업 도구의 기본 설치 대상은 [Paseo](https://paseo.sh)다. 공식 설치 안내로 Paseo를 설치하고, 사용할 agent backend(Claude Code·Codex)를 필요한 만큼 설치·연결한다. 공통 규칙·스킬 연결은 아래 bootstrap으로, 프로젝트별 worktree 설정은 `paseo-setup`으로 처리한다. 사용자가 다른 도구를 명시하면 그 선택을 우선한다.

환경 세팅을 요청하면 `agent-environment`가 선택한 작업에 필요한 추가 도구와 프로젝트 라이브러리까지 에이전트가 직접 설치·연결·검증하도록 담당 스킬로 연결한다. bootstrap은 공통 규칙·스킬·hook 연결을 담당하며 외부 프로그램 설치는 각 스킬의 절차로 수행한다.

새 Mac을 기존 Mac처럼 구성하려면 아래 한 문장으로 [전체 세팅 절차](skills/agent-environment/references/new-machine-setup.md)를 시작한다. 필요한 하위 스킬은 에이전트가 연결하며, 긴 설치 프롬프트를 별도로 붙일 필요가 없다.

```text
agent-environment로 새 Mac mini를 기존 Mac mini처럼 세팅해줘.
```

스킬이 아직 연결되지 않은 새 기기에서는 이 저장소의 `skills/agent-environment/SKILL.md`를 직접 읽도록 요청한다. 기준 장비·설치 위치가 미정이면 그 정보만 확인하고, 장비별 로그인·GUI·OS 권한 단계는 실제 설치 중 안내한다.

Tailscale로 기존 Mac mini와 새 Mac의 실제 연결을 확인하면 기존 장비의 모든 환경·인프라를 이관할지 한 번 질문한다. 이관을 선택하면 로컬 인계 기록을 만들고 이후 작업은 새 Mac mini의 에이전트에서 진행한다. 기존 장비의 서비스 중단·데이터 삭제·운영 전환은 해당 영향에 대한 승인 범위를 따로 확인한다.

| 선택한 작업 | 설치·설정 범위 | 담당 스킬 |
|---|---|---|
| 기본 AI 환경 | Paseo, 선택한 Claude Code/Codex backend, Git·Node.js·Python 3·jq | `agent-environment` |
| 프로젝트 개발·배포 | Paseo CLI, 프로젝트 package manager, `gh`, 필요 시 Supabase/Vercel CLI·Docker | `paseo-setup`, `dev-protocol`, `feature-flow`, `customer-infra-ops` |
| UI·화면 검증·3D | Playwright·Chromium, 작업에 쓰는 Anime.js·Motion·Bklit·Three.js 등 프로젝트 의존성, 선택한 보조 스킬·제작 도구 | `design-workflow`, `dev-review-deck` |
| 현재 Mac ↔ 원격 Mac 화면 접속 | 선택한 VPN·원격 데스크톱 앱, 호스트 전원·화면·입력·선택한 클립보드 설정 | `remote-setup` |
| 원격 코드 편집 | SSH·VS Code·Remote-SSH | `remote-ssh-edit` |
| Mac 간 파일 전송·동기화 | Tailscale·Taildrop·SSH/rsync | `mac-file-sync` |
| 여러 Mac의 AI 환경 동기화 | 승인된 Git commit/push → 다른 Mac의 pull·bootstrap·장치별 검증 | `agent-environment` |
| 공유 계정·봇 | CLIProxy 팀플랜 계정 등록·해지, Hermes 또는 Codex 기반 bot runtime·연동 | `cliproxy-accounts`, `hermes-bot-setup`, `agent-bot-setup` |

기존 설치를 재사용하고 작업에 필요한 누락 항목을 설치한다. 라이브러리는 해당 프로젝트의 packageManager·lockfile과 디자인 게이트를 따른다. 여러 Mac 구성은 현재 기기와 원격 기기 양쪽에서 확인하며, 완료 보고에 장치별 검증과 남은 로그인·GUI·OS 권한 단계를 명시한다.

clone이나 bootstrap 전에 사용할 사람이 checkout 위치를 먼저 정한다. 이미 쓰는 개발 폴더가 있으면 그 구조를 우선하고, 선호가 없을 때만 `~/ai-working`을 제안한다. 원작성자의 상위 폴더 이름을 복사하지 않는다.

```bash
AI_WORKING_ROOT="$HOME/ai-working" # 원하는 절대경로로 변경 가능
git clone https://github.com/oyuns-wishket/ai-working.git "$AI_WORKING_ROOT"
cd "$AI_WORKING_ROOT"
./bootstrap.sh --dry-run
./bootstrap.sh
./bootstrap.sh --status
```

bootstrap은 다음을 수행한다.

- `global/CLAUDE.md`를 Claude에 import하고 Codex `AGENTS.md`에 연결
- 모든 `skills/*`를 Claude와 Codex에 개별 symlink로 연결
- workspace 공통 규칙을 구성된 로컬 workspace에 연결
- hook 파일을 설치하고 Claude/Codex hook manifest를 기존 설정에 병합
- 예전 ai-working 계열에서 관리하던 link와 hook wiring을 현재 public 정본으로 교체
- 기존 memory symlink의 내용을 보존한 뒤 machine-local real directory로 전환
- 교체되는 파일을 `~/.claude/backups/ai-working-<timestamp>/`에 백업

Paseo 보관 시 native 종료 훅이 누락되는 환경에서는 선택적으로
[보관 자원 정리 플러그인](plugins/paseo-resource-cleanup/README.md)을 설치한다.
설계·권한 범위·검증 이력은 [구현노트](docs/impl-notes/2026-10-26-paseo-archive-cleanup.md)에 있다.

다른 경로의 시험용 home에서 검증할 수 있다.

```bash
./bootstrap.sh --target-root /tmp/ai-working-home --dry-run
./bootstrap.sh --target-root /tmp/ai-working-home
./bootstrap.sh --target-root /tmp/ai-working-home --status
```

`--dry-run`은 변경 내용을 보여주며 파일을 바꾸지 않는다. `--status`는 불일치가 있으면 non-zero로 종료한다. 같은 상태에서 bootstrap을 다시 실행하면 변경이 0이어야 한다.

## 업데이트와 여러 머신 동기화

정본을 고친 머신에서 검증하고 commit/push한 뒤 다른 머신에서 실행한다.

```bash
cd "<처음 선택한 ai-working checkout 경로>"
./bootstrap.sh --pull
./bootstrap.sh --status
```

숨은 background 복사는 없다. 각 머신은 같은 public Git 저장소를 pull하고 bootstrap으로 연결 상태를 맞춘다. 로그인, OS 권한, credential은 각 머신에서 따로 관리한다.

## 규칙과 스킬을 추가하는 방법

글로벌 동작을 바꿀 때는 `global/CLAUDE.md`를 수정한다. 특정 반복 작업을 재사용하려면 `skills/<name>/SKILL.md`를 만들고 필요한 script, reference, asset을 그 skill 디렉토리 안에 둔다.

```text
ai-working/
├── global/
│   ├── CLAUDE.md
│   ├── flowpass-input-rules.md  # delivered by a hook before Flowpass input
│   └── governance-hooks.json  # one definition, native runtime adapters
├── hooks/
├── skills/
│   └── <name>/SKILL.md
├── bundles/                  # zip builders for handing a skill set to a colleague
├── workspaces/
├── templates/
├── tests/
├── manifest.json
└── bootstrap.sh
```

변경 후 최소 검증:

```bash
python3 scripts/public_audit.py --history
python3 scripts/validate_skills.py
bash -n bootstrap.sh hooks/*.sh bundles/*/build.sh bundles/*/src/*.sh
node --test tests/*.test.mjs
./bootstrap.sh --target-root "$(mktemp -d)" --dry-run
```

공개 코드에서 막아야 하지만 그 값 자체도 공개하면 안 되는 개인명·고객명은
`~/.config/ai-working/public-audit-denylist.txt`에 한 줄에 하나씩 둔다. CI에는 같은 내용을 base64로 인코딩한
`AI_WORKING_AUDIT_DENYLIST_B64` repository secret을 설정한다. 감사기는 이 목록을 출력하지 않는다.

Skill은 Agent Skills 표준 frontmatter의 `name`, `description`을 포함해야 한다. Claude 전용 도구명이 필요하면 의도를 먼저 쓰고 Codex에서 대응되는 native 기능을 사용하도록 설명한다.

현재 포함된 skill은 다음 영역을 다룬다.

| 영역 | Skill |
|---|---|
| SSOT·환경 | `agent-environment`, `personal-ai-ssot`, `ssotify` |
| 개발 흐름 | `design-workflow`, `dev-protocol`, `feature-flow`, `multi-session-dev`, `paseo-setup`, `systematic-debugging` |
| 기획·검증 | `dev-review-deck`, `gen-spec`, `generate-spec`, `knowns`, `request-card` |
| 덱·시각 산출물 | `aidp-deck-standard`, `work-portfolio` |
| 에이전트·연동 | `agent-bot-setup`, `external-consumer-sync`, `hermes-bot-setup`, `knowledge-wiki`, `online-channel-guide` |
| 인프라·원격 | `customer-infra-ops`, `mac-file-sync`, `project-wiki-context`, `remote-setup`, `remote-ssh-edit` |
| 개인 업무 | `calendar` |
| 채용 스크리닝 | `fde-screening`, `fde-task-screening` |
| 캐릭터 교육 영상 | `video-exp` |

[스킬 통합 기준과 이전 이름 대응표](docs/skill-consolidation.md)를 참고한다. 환경 설치·동기화는 `agent-environment`, 개발 절차는 `dev-protocol`이 소유한다.

UI 변경은 계획 확정·application source 수정 전에 [UI 사전 판정](skills/design-workflow/SKILL.md#ui-변경-사전-판정)을 적용한다. 기존 스타일을 유지해도 메뉴·탭의 내부 분류·배치·탐색이 달라지면 별도로 시안을 판정한다. [강화 근거와 검증 이력](docs/impl-notes/2026-10-27-ui-workflow-preflight.md).

[design-workflow](skills/design-workflow/SKILL.md)는 도메인과 사용자 과업을 분석해 필요한 경우 쉬운 연출 이름·보완 요청문을 제안한다. UI 모션·차트와 [영상·스크롤 시퀀스·실시간 그래픽·게임형·혼합형](skills/design-workflow/references/graphics-production.md)을 기존 시안 과정에서 고르고, AI 제작부터 웹 전달까지 실제 무료·유료 기능에 맞춰 진행한다. 피드백은 원인을 확인해 디자인·구현 또는 재사용 지침을 개선한다.

[aidp-deck-standard](skills/aidp-deck-standard/SKILL.md)는 장표 명세 JSON 하나로 조직 표준 디자인의 단일 HTML 덱을 만들고 브라우저로 검사한다. 값은 이 스킬의 규격이, 모드 판정·검증·전달은 `design-workflow`가 정한다. 로고와 글꼴 파일은 Git에 넣지 않는 장비 로컬 자산이고 `scripts/setup_assets.py`로 준비한다. 동료에게 줄 묶음은 [bundles/aidp-design](bundles/aidp-design/build.sh)이 만든다. [통합 이력](docs/impl-notes/2026-12-08-skill-ssot-consolidation.md).

[video-exp](skills/video-exp/SKILL.md)는 승인된 캐릭터와 목소리로 짧은 행동 장면을 만들고, 정확한 한국어·계산·자막을 로컬에서 합성한다. 원본과 완성본 기준은 로컬 프로필로 연결하며, 재사용 렌더러와 검수 기준은 이 저장소가 소유한다. [구현·검증 이력](docs/impl-notes/2026-10-21-character-explainer-video.md).

[work-portfolio](skills/work-portfolio/SKILL.md)는 작업 코드·문서·화면에서 개인 역할과 확인된 결과를 찾아 고객·파트너에게 보여줄 HTML 포트폴리오 덱으로 만든다. 편집용 원고와 비공개 근거를 덱과 분리하고, 기존 사례의 추가·갱신에도 사용한다. [구현·검증 이력](docs/impl-notes/2026-11-04-work-portfolio.md).

## 개인화

다른 사람이 이 저장소를 자기 AI SSOT로 사용할 때는 bootstrap보다 먼저 `personal-ai-ssot` skill로 인터뷰한다. 사용하는 장비, AI 도구, checkout 위치, 폴더와 파일 이름, 업무 흐름을 정한 다음 fork 또는 새 정본을 그 위치에 만들고 연결한다.

```text
skills/personal-ai-ssot/SKILL.md를 읽고 한 번에 한 질문씩 인터뷰해서
이 fork를 내 AI SSOT로 개인화해줘. 연결 전에 dry-run 결과를 보여줘.
```

한 대의 Mac과 한 AI 도구만 써도 된다. 선택하지 않은 원격 접속, 회사 연동, 외부 서비스는 설치하지 않는다.

## Hook

| 파일 | 역할 |
|---|---|
| `block-dangerous.sh` | 위험한 shell 명령 차단 |
| `preview-db-guard.mjs` | 보호 branch와 production DB 오접속 방지 |
| `dev-resource-guard.mjs` | local DB/Docker 자원 점검과 세션 소유 자원 정리 |
| `pre-tool.sh` | 승인 범위를 검증한 DB 변경의 실행 표시 확인 |
| `session-entry.mjs` | Git 정보와 최대 8 KiB HANDOFF를 한 번 제공 |
| `prompt-wiki-context.mjs` | wiki 연결 프로젝트에서 요청마다 관련 wiki 문서를 최대 4건, 한 줄 요약·경로와 함께 제시(본문 미주입, 세션 내 중복 제외) |
| `screening-harness.sh` | 스크리닝 어댑터 호출의 단계 순서·지시문 전달을 확인(스킬·번들이 없는 장비와 다른 명령에는 영향 없음) |
| `flowpass-input-rules.mjs` | Flowpass MCP 입력 호출을 요청마다 한 번 보류하고 `global/flowpass-input-rules.md`를 거부 사유로 전달(조회 도구는 통과) |
| `handoff-sync.sh` | 비활성 호환 진입점; 파일 수정·commit·push 없음 |
| `scripts/statusline.mjs` | 선택적 모델·프로젝트·컨텍스트 사용률 표시; 외부 플러그인 불필요 |

매 편집 lint·문서 알림은 기본 등록에서 제외한다. 필요한 검증은 작업 완료 시 실행한다. 열린 이슈·디스크 시작 조회는 각각 `AI_WORKING_STARTUP_ISSUES=1`, `AI_WORKING_STARTUP_DISK=1`로 선택한다.

Hook 설정은 기존 Claude/Codex 설정 전체를 덮지 않는다. ai-working이 관리하는 hook command만 현재 manifest로 교체하고 다른 도구의 hook은 보존한다.

설치 연결과 실제 동작 점검은 구분한다. [Hook 동작·복수 workspace 설정](docs/hook-behavior.md)에서
로컬 설정과 회귀 검증 절차를 확인한다. [작업별 측정](docs/task-metrics.md)은 명시적으로 연결한 세션의
사용량·시간·검증 결과를 machine-local 상태로 기록한다. Claude·Codex가 같은 규칙을 읽게 만든 구조와 재검증 절차는
[규칙 통일 개선 이력](docs/rule-unification-history.md)에 있다. 전역 규칙 내용 개선은 `docs/impl-notes/`에
날짜별로 남긴다(최근: [FDE 역할·작업 흐름 통합·교차 리뷰](docs/impl-notes/2026-10-12-global-rules-fde-cross-review.md)). skill 변경 이력도 같은 곳에 둔다(최근: [개발배포 직후 worktree·자원 자동 정리](docs/impl-notes/2026-10-25-cleanup-before-production.md), [knowns 호출 주체 정리](docs/impl-notes/2026-10-13-knowns-orchestration.md), [Paseo 자동 제목 한국어화](docs/impl-notes/2026-10-13-paseo-korean-title-style.md), [wiki-context 공통 루트 주제 섹션](docs/impl-notes/2026-10-19-wiki-context-common-root-sections.md), [force push 가드 해제·history 스크럽](docs/impl-notes/2026-10-19-allow-force-push-and-scrub-history.md), [wiki-context Git 조회 batching](docs/impl-notes/2026-10-19-wiki-context-git-batching.md), [요청별 wiki 맥락 hook](docs/impl-notes/2026-10-22-prompt-wiki-context.md), [wiki 문서 요약 제시](docs/impl-notes/2026-10-25-prompt-wiki-summaries.md), [route 구체 용어 가중](docs/impl-notes/2026-10-25-route-specific-phrase-weight.md), [wiki hook 사람 프롬프트 한정](docs/impl-notes/2026-10-31-prompt-wiki-human-prompts-only.md), [knowns 한국어 제목 규칙](docs/impl-notes/2026-10-20-knowns-korean-titles.md), [knowns 파일명·본문 한국어](docs/impl-notes/2026-10-25-knowns-korean-filename-body.md), [knowns 기존 지식 대조 필수화](docs/impl-notes/2026-10-27-knowns-existing-knowledge-check.md), [Paseo 제목 CLI 이름 변경](docs/impl-notes/2026-10-14-paseo-title-cli-rename.md), [dev server 메모리 누적 재발 방지](docs/impl-notes/2026-10-19-dev-server-memory-guard.md)).

## 필요한 도구

- `git`
- `node`, `python3`, `jq`
- macOS 또는 Linux의 표준 shell 도구

각 skill이 요구하는 선택 도구는 해당 `SKILL.md`에 적는다.

## 라이선스

이 저장소는 [MIT License](LICENSE)로 공개한다. fork와 개인화, 수정, 재배포가 가능하다.

## 되돌리기

변경 전 파일은 `~/.claude/backups/`에 보존된다. 설치 연결을 해제할 때는 먼저 `./bootstrap.sh --status`로 현재 대상을 확인하고 필요한 symlink/import/hook만 제거하거나 백업을 복원한다. machine-local memory 디렉토리는 자동 삭제하지 않는다.

- [Resource cleanup completion](docs/impl-notes/2026-10-28-resource-cleanup-completion.md): session-owned temporary servers, disposable containers and cleanup receipts.

- [Agent bot development mode](skills/agent-bot-setup/references/development-mode.md): CLI-first native development, durable task memory, scoped writes and daily maintenance. [Change record](docs/impl-notes/2026-10-31-agent-development-mode.md).
- [Agent quality and recovery evidence](docs/impl-notes/2026-11-01-agent-quality-evidence.md): measured parity, delivery receipts, bounded recovery and nondeveloper acceptance.

- [Organization-wide agent scope and durable recovery](docs/impl-notes/2026-11-02-agent-organization-scope.md)

- [Invited-channel mention admission](docs/impl-notes/2026-11-02-agent-mention-admission.md): authenticated participants, conversation continuity and shared execution/delivery policy.

- [Flowpass input rules](docs/impl-notes/2026-11-21-flowpass-input-rules.md): a hook holds the first Flowpass input call of each request and delivers the rules file.
- [Codex global policy as a generated file](docs/impl-notes/2026-11-30-codex-policy-render.md): `~/.codex/AGENTS.md` is a generated managed block instead of a symlink, so installers such as Flowpass keep their own block without writing into this repository.

- [Standard deck skills and design-workflow](docs/impl-notes/2026-11-21-design-workflow-standard-deck-skill.md): a deck spec supplied by a standard deck skill counts as the deck master, so the skill supplies values and design-workflow supplies mode, records, verification and delivery.

- [Skill SSOT consolidation](docs/impl-notes/2026-12-08-skill-ssot-consolidation.md): a full local inventory, the deck standard skill and the colleague bundle builder moved into this repository, long-uncommitted skills published, and the history audit failure that had stopped CI removed.

- [CLIProxy account hand-over](docs/impl-notes/2026-12-22-cliproxy-accounts.md): register/release shared Claude/Codex accounts through the proxy Management API with no token backup, `cswap` removed, and a review of what the one-person-per-account rule still needs.

- [Agent tool auto-update](docs/impl-notes/2026-12-27-agent-tools-auto-update.md): why new models never appeared in Paseo (compiled manifest, no npm auto-update, desktop update only on quit, daemon never restarted) and the hourly job that upgrades Claude Code, Codex, Paseo CLI/app and restarts the daemon when idle.

### Shared screening entrypoints

- [fde-screening](skills/fde-screening/SKILL.md): resume screening through the locally registered domain engine.
- [fde-task-screening](skills/fde-task-screening/SKILL.md): take-home assignment screening through the same native adapter.
- [Implementation and verification](docs/impl-notes/2026-11-23-screening-codex-ssot.md). Private criteria stay outside this public repository.
- [Result contract follows the bundle](docs/impl-notes/2026-12-09-screening-result-contract.md): results pass the bundle's report path, score split and reasons through unchanged; criteria numbers are never copied here.
