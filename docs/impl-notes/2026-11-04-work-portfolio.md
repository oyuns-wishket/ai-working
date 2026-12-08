# 2026-11-04 Work portfolio skill

## 목표 / 확정 사항
- 작업물을 고객·파트너의 수주와 신뢰 확보에 쓰는 근거 기반 사례로 전환한다.
- 스킬 정본은 `skills/work-portfolio/`이며 고객 사례 원본은 이 공개 저장소에 저장하지 않는다.

## Gate evidence
- 사용자 요청: 자신의 작업물을 포트폴리오로 만드는 스킬 생성.
- 실제 답: 고객·파트너 대상, 수주와 신뢰 확보 목적.
- 결과물 형식: 사용자의 실제 답 `html 덱`. 기본 산출물을 HTML 덱으로 확정하고 형식 재질문을 제거한다. 편집용 원고와 비공개 근거는 별도로 유지한다.
- 승인 범위: 스킬 작성·로컬 검증·설치. 공개 commit/push 및 실제 고객 사례 게시 승인은 없음.
- UI 사전 판정: 이번 변경은 스킬 지침이며 화면·시각 산출물을 생성하지 않는다. 실제 제작 시 design-workflow를 적용하도록 연결한다.
- 개인 동기화 저장소 main 직접 반영 예외를 사용한다. 착수 시 working tree가 깨끗함을 확인했다.

## Issue tracking
- `portfolio` 검색으로 열린 issue와 PR 각각 최대 10개 조회: 둘 다 0건.
- 별도 issue 생성 생략: 이번 세션의 스킬 작성 범위와 후속을 이 노트에서 추적한다.
- Wiki 조회 없음: 저장소 규칙상 tooling repository는 wiki binding 대상이 아니다.

## 사각지대와 확인 방법
- 구현 완료와 고객 업무 성과 혼동: 주장별 출처·기간·측정 조건·확인 수준을 기록한다.
- 팀 기여를 개인 성과로 전환: 역할 근거가 없으면 담당 범위 질문 또는 미확인 처리한다.
- 고객 정보 공개: 자료 접근 권한과 공개 가능 범위를 분리하고 외부 산출물을 점검한다.
- 기존 스킬 중복: dev-review-deck은 화면 증거, design-workflow는 실제 시각 제작을 소유한다.

## 계획 / 수용 기준
1. 공통 작성 절차와 재사용 가능한 사례 템플릿을 만든다.
2. 현실적 입력으로 독립 검토하고 README·검증 경로·HANDOFF를 연결한다.
3. skill validator, public audit, 기존 hook/bootstrap tests를 실행하고 bootstrap dry-run 후 로컬 연결을 확인한다.
- 수용 기준: 미측정 성과를 생성하지 않음, 역할·근거 추적 가능, 고객 원본을 공개 SSOT에 넣지 않음, 기존 승인 재사용, 형식별 제작 절차 연결.

## 판단 근거
- 기능 목록보다 고객의 업무 문제·선택 이유·실제 결과를 우선한다.
- 외형을 고정하는 템플릿 대신 사례 원고와 비공개 근거를 분리한다.
- 단일 지침 스킬이므로 새 실행 스크립트나 별도 앱은 만들지 않는다.

## DEVIATION
없음.

## 검증 / 후속
- `python3 scripts/validate_skills.py`: 26 skills 통과.
- 공식 `quick_validate.py`: 기본 Python의 PyYAML 부재로 첫 실행 실패. `uv run --with pyyaml python .../quick_validate.py skills/work-portfolio`의 격리 의존성으로 재실행해 통과했다. 프로젝트 의존성은 변경하지 않았다.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: 96개 통과.
- `node --test tests/*.test.mjs`: 82개 중 81개 통과, resource guard의 process cwd 기대값 한 건 실패(`unknown`). 변경 전 HEAD를 임시 경로에 추출해 해당 테스트만 실행하면 통과, 현재 코드에서도 단독 재실행 시 32 scenarios 통과. 이 hook과 테스트는 이번에 변경하지 않았다. 병렬 실행 영향 가능성은 있으나 원인은 확정하지 않았고 전체 suite 성공으로 보고하지 않는다.
- `python3 scripts/public_audit.py --history`: 기존 agent-bot 문서의 tree/history `local_denylist`로 실패. 해당 파일은 이번 diff에 없으며 민감 일치값은 출력하거나 기록하지 않았다. 이번 변경 6개 파일(미추적 파일 포함)을 같은 `scan_blob`/`patterns`로 별도 검사해 통과했다. 전체 감사 통과를 대체하지 않는다.
- `bash -n bootstrap.sh hooks/*.sh`, `git diff --check`: 통과.
- bootstrap dry-run: 새 스킬 링크 2개만 변경 예정. 실제 적용 2개 / 문제 0개. `./bootstrap.sh --status`: 정상 80개. Claude와 Codex가 정본의 같은 디렉토리를 참조한다.
- 독립 행동 검증: 가상 입력의 예상 80% 절감을 실측 성과에서 제외, 팀 기록으로 역할 구분, 교육자료 전달과 고객 자립 구분, 익명 원고와 내부 근거 분리 확인. 인접 기능 검증 요청은 dev-review-deck으로 분류하고 기존 게시 승인 재질문 없이 재사용하는 경계도 확인했다. 실제 고객 데이터·게시 작업은 수행하지 않았다.
- 기본 결과물 형식은 HTML 덱으로 확정했다. 웹사이트·PDF·PPTX는 별도 요청이 있을 때만 만든다. 장별 핵심 메시지, 전체 장 탐색, 모바일 가독성, 비공개 근거의 HTML 미포함을 수용 기준에 반영했다. 실제 덱 디자인·비율·탐색 방식은 제작 시 기존 마스터 또는 design-workflow에서 결정한다.
- HTML 덱 기본값 반영 후 skill validator(26개), 공식 quick validator, 변경 파일 공개 검사, diff check 및 양쪽 설치 경로의 실제 본문 확인을 통과했다. 지침만 변경해 hook/bootstrap 전체 테스트는 반복하지 않았다. 실제 덱 생성·렌더 검증은 이번 스킬 작성 범위에 포함되지 않는다.
- commit/push 미실행. 공개 이력 감사 실패는 별도 정리가 필요하며 이번 작업에서 기존 문서나 Git 이력을 변경하지 않았다.
- 새 앱·서버·Docker·task worktree를 만들지 않았다. baseline 진단용 임시 추출 폴더는 진단 종료 시 제거했다.
