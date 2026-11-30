# 2026-11-30 wiki 프롬프트 맥락 P0·P1 — 평가 기준선과 검색 개선

## 목표 / 확정 사항
- 상위 계획: oyunseong-wiki `.system/docs/impl-notes/2026-11-30-raw-faithful-wiki.md`(세컨브레인 고도화). 이 노트는 그중 P0(측정)와 P1(검색 개선)만 다룬다.
- 목표: 프롬프트를 쳤을 때 이어지는 작업과 필요한 지식이 빠짐없이 주입되게 한다. 보류·제외를 늘리지 않는다.

## Gate evidence
- 사용자 요청·답변: (11-30) 계획 승인 "ㅇㅇ ㄱㄱㄱ" → P0·P1 착수. 의미 검색(임베딩)은 "P1 측정 후 결정".
- 확인 질문: 골든셋 10건의 정답 문서 확인은 보고 때 요청한다(측정은 세션 열람 기준으로 먼저 진행).
- 승인된 범위: 두 task worktree에서 코드·테스트·문서 수정, 로컬 평가. 설치본 반영·push는 보고 뒤.
- 미승인 가정: registry의 다른 항목 변경, 임베딩·새 서비스, 저장 파이프라인(P3) 변경.

## 계획
- P0: 실제 세션 로그에서 "사용자 프롬프트 다음에 에이전트가 실제로 연 sys-wiki 문서"를 정답으로 삼아 골든셋 53건 생성(`~/.local/state/oyunseong-wiki/evals/context-golden.json`, Git 밖). `eval_context.py`로 recall·hook_recall·hit_rate·latency 측정.
- P1: record 정렬, 만료 문서 표시, 한글 유사 표기, 오타 사전, 그래프 tie-break, 비Git 작업 폴더·wiki 내부 고객 폴더 연결, hook 문구.

## 결과 (golden 53건, 실제 cwd 기준)
| 지표 | 기준선 | P1 후 |
|---|---|---|
| recall(정답 문서 주입 비율) | 0.159 | 0.345 |
| hit_rate(정답 1개 이상) | 0.264 | 0.585 |
| repo-only(wiki 미연결) | 36 | 1 |
| 오류(비Git 폴더) | 11 | 1 (`/private/tmp/fp` 삭제됨) |
| record 주입 | 0 | 22 |
| latency p95 | 0.72s | 0.83s |

연결된 상태로 가정한 비교(검색 품질만): recall 0.292 → 0.372, hit_rate 0.509 → 0.642.

## 판단 근거
- record 정렬: 지식 먼저 정렬하면 4칸이 다 차서 record가 한 번도 안 나왔다(343건 중 0건). 점수 하나로 섞고, "이어서·계속" 같은 이어가기 말에는 record에 +30.
- 만료 문서: 숨기면 지금 하는 일의 맥락이 사라진다(GJ 세금계산서 발급 범위 문서가 11/24 만료로 2개 질의에서 빠짐). `freshness` 라벨을 달아 주고 `stale`로 보고한다.
- 유사 표기: 음절 bigram이 자모 정규화보다 나았다(0.372 vs 0.354). 자모 버전은 폐기했다. 오타는 `QUERY_SYNONYMS`로 처리한다(관측된 것만 추가).
- 그래프: 이웃 점수를 크게 더하면 직접 일치 문서를 밀어냈다(0.363 → 0.336). +5 tie-break만 남긴다.
- 비Git 폴더: `~/dev-oh` 같은 기획·보고 작업은 wiki가 전혀 안 붙었다. wiki owner의 opt-in(`defaults.non_git_common`)일 때 AIDP 공통 범위만 준다. 고객 범위는 절대 주지 않는다.
- wiki 내부 고객 폴더: cwd가 `sys-wiki/aidp/cntv`인 CNTV 세션 25건이 repo-only였다. 그 폴더를 쓰는 connected 프로젝트가 하나로 정해질 때만 그 프로젝트의 read scope를 빌린다. write target은 비운다.

## ⚠️ DEVIATION
- ⚠️ 계획은 "1~2 hop 경량 PPR 재순위"였다 → 대응: 측정 결과 recall이 떨어져 tie-break(+5)로 축소 → 리뷰: 자체 확인(측정값 기록).
- ⚠️ 계획에 없던 자모 정규화를 시도했다 → 대응: 측정 후 폐기, 오타 사전으로 대체 → 리뷰: 자체 확인.

## 남은 한계
- recall 0.345는 목표 0.85와 멀다. 주요 원인은 다음 셋이다.
  - (1) 정답 문서가 질의와 단어를 거의 공유하지 않는다(cntv-22 "개당 택배비" ↔ "방송 상품 택배비 분리 전환 안내 덱").
  - (2) 공통 범위에서 일반 문서가 상위를 차지한다(aidp-common-10).
  - (3) 정답 자체가 "에이전트가 연 문서"라 잡음이 있다.
- (1)은 P3(노트에 맥락 머리말·별칭 보강)와 P6(의미 검색) 판단 근거다. 계획대로 P1 측정 후 결정한다.

## 다음에 참고
- 측정: `python3 skills/project-wiki-context/scripts/eval_context.py --golden ~/.local/state/oyunseong-wiki/evals/context-golden.json [--project-key project_if_connected] [--wiki-root <worktree>] --baseline <이전 리포트>`
- `--wiki-root`를 안 주면 설치된 adapter의 primary wiki를 읽는다. 브랜치의 registry 변경을 재려면 worktree를 지정한다.
