# 덱 명세 JSON

`build_deck.py`가 읽는 입력이다. 모든 문자열은 그대로 이스케이프되어 들어간다(HTML 태그 불가). 제목에만 `\n` 줄바꿈을 허용한다.

## 최상위

| 필드 | 필수 | 설명 |
|---|---|---|
| `title` | ✔ | 문서 `<title>` |
| `org` | | 표지 푸터 왼쪽 문구 (예: `회사명 사업부 · 그룹명`) |
| `brand` | | 차트·마무리 장표 푸터의 로고 옆 라벨 (예: `그룹명`) |
| `slides` | ✔ | 장표 배열. 2~60장. 첫 장은 `layout: "cover"` |

## 장표 공통

| 필드 | 필수 | 설명 |
|---|---|---|
| `layout` | | `cover` · `chart`(기본) · `closing` |
| `title` | ✔ | 40자 이내(공백 포함). cover 는 `\n` 으로 2줄 가능 |
| `columns` | cover·closing | 1~3개 `{metric, label}` |
| `visual` | chart | 아래 시각 객체 하나 |
| `notes` | | 발표자 노트 문단 |
| `sources` | | 근거 문자열 배열 |

## 시각 유형 (`visual.type`)

| type | 쓰임 | 상한 | 필드 |
|---|---|---|---|
| `hbar` | 현재→목표 가로 비교 | 4행 | `rows[] = {title, from:{tag,pct}, to:{tag,pct}, delta}` |
| `bullet` | 목표·최소·도전 기준 게이지 | 4행 | `legend[]?`, `rows[] = {name, sub?, fill, min?, stretch?, value, value_sub?}` (pct 0~100) |
| `org` | 책임 주체 바 + 팀 카드 | 팀 4 · 역할 4 | `top:{who, roles[] = {icon,label}}`, `teams[] = {name, count?, stat, meta[≤2]?, new?}` |
| `impact` | 상하 연결(사업부→개인) | 4단 · 단당 숫자 3 | `tiers[] = {who, style?: plain\|primary\|dark, nums[] = {b, span?}}` |
| `icons` | 원칙·기준 2×2 카드 | 2~4장 | `cards[] = {icon, title, sub?, accent?}` |
| `bars` | 세로 막대(+목표선, +누적 꺾은선) | 2~6범주 | `unit?, max, step?, legend[]?, target?:{value,label?}, categories[] = {label, sub?, value, fill?: muted\|mid\|accent\|dark\|pale\|line, display?}`, `line?:{values[], max?, step?, unit?, labels[]?}` |
| `steps` | 계단식 상승 단계 | 2~5단계 | `steps[] = {title, sub?, caption?}` |
| `svg` | 손으로 그린 도형 | — | `viewBox` (`0 0 1080 H`, H 340~429), `label`, `body`(svg 내부 마크업), `legend[]?` |
| `html` | 규격 컴포넌트를 직접 조합 | — | `body`(design-system.md §5 의 마크업) |

`legend[]` 항목은 `{label, color?, kind?: swatch|line|tick}` 이다. 아이콘 이름: `shield clock code users target trend layers check book zap award briefcase calendar message database git star flag`.

## 모션 지연

빌더가 기준 덱과 같은 간격(제목 40ms, 첫 시각 100~120ms, 행마다 +95~105ms, 값 라벨 +110~130ms)으로 `--d`를 자동 배정한다. `svg`·`html` 타입은 직접 `class="dk-anim-up" style="--d:…ms"`를 붙인다.

## 오류

`SPEC ERROR slides[i].visual…: 이유` 형식으로 위치를 찍고 종료 코드 2. 제목 길이, 행 수 상한, `max` 초과, 알 수 없는 아이콘·유형, 외부 리소스·스크립트가 대표적인 거부 사유다.
