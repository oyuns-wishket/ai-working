---
name: aidp-deck-standard
description: >-
  AIDP 발표 덱(HTML)을 AIDP 덱 디자인 표준으로 만든다. 장표 명세 JSON 하나로 Pretendard 내장 단일 HTML
  16:9 덱을 생성하고(표지·차트·마무리 레이아웃, 가로 비교 막대·불릿 게이지·조직 카드·KPI 연결·아이콘 그리드·
  세로 막대·계단 도형·직접 그린 SVG), 발표 모드·발표자 노트·인쇄 PDF 를 포함하며 Playwright 로 overflow·
  폰트·외부 리소스를 검사한다. 기준은 2027 딜리버리 그룹 KPI 덱이다. Use when "AIDP 덱", "AIDP 발표자료",
  "우리 덱 디자인으로", "KPI 덱처럼", "덱 표준", "HTML 덱 만들어", "aidp-deck", or "aidp-deck-standard".
  A4 보고서·제안서 PDF 는 aidp-document-standard, 자유 스타일 덱은 decks:make-ppt 가 맡는다.
  시작할 때 design-workflow 스킬을 함께 불러 모드 판정·검증·전달 절차를 적용한다.
---

# aidp-deck-standard — AIDP 덱 디자인 표준

AIDP 조직의 **발표 덱(HTML)** 규격이다. 정본은 `references/design-system.md`(토큰·레이아웃·컴포넌트·SVG·모션 규칙)이고,
`scripts/build_deck.py`가 그 규격의 마크업을 그대로 찍어 낸다. 이 문서는 진입 순서와 경계만 담는다.
**프로젝트 사실·숫자를 추정해서 채우지 않는다.** 장표에 들어갈 수치와 문장은 사용자 자료에서만 가져온다.

`<skill-dir>`는 이 `SKILL.md`가 있는 절대 디렉터리다.

| 이름 | 경로 |
|---|---|
| 빌더 | `python3 '<skill-dir>/scripts/build_deck.py' SPEC.json -o deck.html` |
| QA | `node '<skill-dir>/scripts/qa_deck.mjs' deck.html [--pdf out.pdf] [--shots DIR] [--all-shots]` |
| 명세 예시 | `<skill-dir>/examples/sample-deck.json` (10장, 컴포넌트 전종) |
| 명세 필드 | `references/spec.md` |
| 디자인 규격 | `references/design-system.md` |
| 로컬 자산 준비 | `python3 '<skill-dir>/scripts/setup_assets.py'` (로고·글꼴 상태 확인과 준비) |

## 0. 역할 경계

- 산출물은 **단일 HTML 파일**이다. 폰트(Pretendard Variable, OFL)·로고·CSS·JS 를 모두 인라인하고 외부 리소스는 0개다.
  인쇄하면 16:9 장표가 한 장씩 PDF 가 된다.
- `aidp-document-standard`(A4 제안서·보고서 PPTX·PDF)와 다른 규격이다. "제안서·견적서·중간보고서"는 그쪽으로 보낸다.
- `decks:make-ppt`는 자유 스타일 덱이다. 사용자가 AIDP 덱·우리 디자인이라고 하면 이 스킬이 맡고, 표준 유형 장표에는 새 시안·무드 탐색을 하지 않는다(직접 쓰는 장표는 §1).
- `assets/`(CSS·JS·로고·폰트)는 규격이다. 장표를 맞추려고 CSS 를 고치지 않는다. 규격 개정은 `design-system.md`와 함께 별도 변경으로 올린다.

## 1. design-workflow 와 함께 쓴다

덱 작업은 **내용을 모으기 전에 `design-workflow` 스킬을 먼저 부른다.** 스킬 호출 도구가 있으면 `design-workflow`(플러그인으로
설치했으면 `development:design-workflow`)를 호출하고, 없으면 설치된 그 스킬의 `SKILL.md`와 `references/standalone-visuals.md`를 읽는다.
값은 이 스킬이, 절차는 `design-workflow`가 정한다.

| 정하는 것 | 따르는 곳 |
|---|---|
| 색·글꼴·프레임·컴포넌트·모션 값, 장표 마크업 | 이 스킬의 `references/design-system.md`와 `assets/` |
| 모드 판정, 결정 기록, 전 장 검증, 전달 | `design-workflow` |

`design-workflow`의 판정에는 아래 사실을 입력으로 쓴다. 그 스킬의 문서가 덱 정본을 마스터 슬라이드·`DECK.md`로만 적고 있어도 같다.

- **덱 정본은 이미 있다.** `design-system.md`, `assets/`, 빌더가 덱 규격이고 덱 정본이다. 표준 덱 생성은 `new`가 아니라 `small-feature`이고,
  인터뷰·시각 방향·고해상도 시안 단계는 `design-system.md` 위치를 근거로 `N/A`다.
- **표준 유형 장표에는 시안을 만들지 않는다.** `cover`·`closing` 레이아웃과 `references/spec.md`의 `hbar`·`bullet`·`org`·`impact`·
  `icons`·`bars`·`steps`는 빌더가 명세 값만으로 찍어 내므로 새 표현이 아니다. 기록에는 `design-workflow`의 분기 이름을 쓴다. 이 표준을 채택한
  사용자 결정이 기록에 남아 있으면 승인 패턴 재사용, 없으면 기존 코드 패턴 재사용(미승인)이다. 근거에는 `design-system.md` 위치와 쓴 시각 유형
  이름을 적는다. `design-system.md` 자체는 사용자 결정 기록이 아니다.
- **직접 쓰는 장표는 새 표현 판정을 받는다.** `svg`·`html` 타입은 마크업을 직접 쓴다. `design-system.md`가 구성까지 정해 둔 컴포넌트를 그 구조
  그대로 채우는 경우에만 새 표현이 아니다. 구성을 새로 짠 도형·조합은 새 표현이고, 같은 내용의 시안 세 개와 추천을 보여 주고 고르게 한다.
  여러 장이면 그 장표들을 함께 담은 세 개로 비교한다. "시안 없이 바로"라는 요청도 이 시안을 면제하지 않는다. 색·글꼴·모션은 이때도
  `design-system.md` 안에서만 고른다.
- **도구 기본값은 가져오지 않는다.** `design-workflow`의 차트·모션 라이브러리를 덱에 넣지 않는다. 덱은 외부 리소스 0개가 규격이고
  모션은 `design-system.md` §7 의 클래스만 쓴다.
- **표준을 벗어나는 요청은 이 스킬의 일이 아니다.** 색·글꼴·톤을 바꾸거나 다른 디자인의 덱이면 표준 그대로의 생성이 아니다.
  `design-workflow`로 모드를 다시 판정하거나(전체 인상을 바꾸면 `rebrand`) `decks:make-ppt`로 넘긴다.

시작할 때 판정을 한 줄로 알린다. 예: "모드 `small-feature`, AIDP 덱 디자인 표준 그대로 생성, 표준 유형 장표는 시안 없음".
장표 설계 뒤 직접 쓰는 장표가 생기면 그 장수와 시안 대상 여부를 다시 알린다.

`design-workflow`가 없으면 멈추지 않는다. 시작할 때 적용하지 못한 사실을 알리고 이 스킬의 절차만으로 만든다. 직접 쓰는 장표의 시안 세 개와
사용자 선택은 그대로 거치고, §2 의 5번에서 실제로 확인한 항목과 하지 못한 항목을 보고한다.

## 2. 요청을 받으면

§1 의 판정을 먼저 알린 뒤 아래 순서로 한다.

1. **내용 확보** — 덱 제목, 조직명(표지 푸터), 브랜드 라벨(푸터 로고 옆), 장표별 제목과 수치를 사용자 자료에서 모은다.
   자료가 없으면 묻는다. 장표 수는 내용이 정한다(2~60장).
2. **장표 설계** — 장표 하나 = 제목 1줄(40자 이내) + 시각 1개. 설명 문장·불릿 문단은 장표에 두지 않고 `notes`(발표자 노트)로 보낸다.
   시각 유형은 `references/spec.md`의 표에서 고른다. 비교는 `hbar`, 목표·기준선은 `bullet`, 조직은 `org`, 상하 연결은 `impact`,
   원칙·기준 나열은 `icons`, 추이는 `bars`, 단계는 `steps`. 맞는 유형이 없을 때만 `svg`를 `design-system.md` §6 규칙대로 손으로 그린다.
3. **명세 작성** — `examples/sample-deck.json`을 복사해 내용을 바꾼다. 빈 JSON 을 처음부터 쓰지 않는다.
4. **생성** — `build_deck.py`로 만든다. 명세 오류는 `SPEC ERROR`로 위치와 이유를 찍으므로 그대로 고친다.
5. **QA** — `qa_deck.mjs`로 overflow·제목 줄 수·폰트·콘솔 오류·외부 리소스·읽기 모드 이동·좁은 화면 툴바를 검사하고 `--shots DIR --all-shots`로 전 장 스크린샷을 찍어
   **직접 본다**(`--shots`만 주면 첫 장·마지막 장·문제 장만 찍는다).
   문제는 명세(글자 줄이기, 행 줄이기, 장표 나누기)에서 고친다. CSS 를 건드리지 않는다.
   이어서 `design-workflow`의 `references/standalone-visuals.md` 검사 표에서 `qa_deck.mjs`가 보지 않는 항목을 전 장에 직접 확인한다.
   적어도 원본 자료와 수치·단위·기준일 대조, 방향키 넘김과 발표 모드, 모션 축소 설정에서의 표시, 좁은 화면, PDF 를 냈으면 다시 열어
   장 수와 글꼴, 직접 쓴 장표가 `design-system.md` §9 금지 항목을 지켰는지를 본다(빌더와 QA 는 색·글꼴 값을 검사하지 않는다).
   문제가 명세로 고쳐지지 않고 `assets/`나 빌더에서 나오면 산출물을 손으로 고치지 않고 증거와 함께 그대로 보고한다.
6. **전달** — HTML 파일 경로와 QA 결과, 5번에서 확인한 항목과 하지 못한 항목을 보고한다. 결정 기록은 `design-workflow`가 정한 위치에 남긴다.
   브라우저 미리보기는 사용 중인 환경의 HTML 공유 규칙(Tailscale 주소 등)을 따른다. PDF 가 필요하면 `--pdf`로 함께 낸다.

## 3. 지킬 것

- 수치는 명세에 적힌 그대로 표시된다. 단위·기준일이 빠진 숫자는 넣지 않는다.
- 강조색은 파랑 하나. `accent`/`is-new`/`is-primary`/`is-accent`는 장표당 1~2곳만 쓴다.
- 이름·개인정보를 장표에 넣지 않는다. 역할·팀명으로 쓴다.
- `svg`·`html` 타입에는 `<script>`·`<style>`·외부 URL·이벤트 속성을 넣을 수 없다(빌더가 거부한다).
- `--no-embed-font`는 초안 확인용이다. 외부에 보내는 파일은 폰트를 내장한다(약 2.8 MB).

## 4. 환경

로고(`assets/aidp-logo.svg`)와 글꼴(`assets/fonts/PretendardVariable.woff2`)은 공개 저장소에 넣지 않는 장비 로컬 자산이다. 없으면 빌더가
`ASSET ERROR`로 멈춘다. `setup_assets.py`로 상태를 보고, 이 스킬의 다른 사본이 있으면 `--from <그 디렉터리>`, 없으면 로고는 `--logo <파일>`,
글꼴은 `--fetch-font`(고정한 판을 내려받아 해시를 확인한다)로 놓는다. 로고를 구할 수 없으면 만들어 내지 않고 사용자에게 파일을 요청한다.

Python 3.10+ 만 있으면 생성된다. QA 는 Node 18+ 와 Playwright(프로젝트 또는 `npm -g`)가 필요하고, 없으면 종료 코드 3 으로 알린다.
그때는 QA 를 건너뛴 사실을 보고하고 Chrome headless 스크린샷 등 가능한 수단으로 전 장을 눈으로 확인한다. 확인하지 못한 장과 항목은
미실행으로 보고한다.
