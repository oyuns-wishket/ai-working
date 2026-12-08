# AIDP 덱 디자인 시스템 v1

> 상태: `draft` · 2026-11-15 · 출처: 2027 딜리버리 그룹 KPI 덱(HTML 20장). 이 문서는 `scripts/build_deck.py`가 그대로 찍어 내는 마크업·CSS의 **판정 기준**이다. 직접 `svg`/`html` 장표를 쓰거나 결과물의 표준 준수를 판단할 때 읽는다. 수치는 모두 기준 덱의 CSS·마크업에서 대조했다.

## 1. 원칙

- 장표 하나 = **제목 1줄 + 시각 1개**. 디스크립션 문장, 아이브로우, 각주, 불릿 문단은 장표에 두지 않는다.
- 숫자가 주인공이다. 수치는 굵게(700 이상), 색은 파랑(`--dk-blue`) 또는 잉크(`--dk-ink`) 둘 중 하나.
- 근거·설명·출처는 장표 밖 발표자 노트(`details.dk-speaker`)에 쓴다. 장표에서 뺀 문장은 노트로 간다.
- 프레임은 16:9, 폭 1280 기준. 글꼴·간격은 컨테이너 단위(`cqw`)라 어느 폭에서도 같은 비율로 보인다.
- 단일 HTML 파일. 글꼴·로고·스크립트를 모두 인라인하고 외부 리소스는 0개다.
- 강조색은 파랑 하나. 보조 구분은 잉크·회색 단계로만 한다.

## 2. 색 토큰

`:root`에 선언된 토큰 전부다. 장표 안에서 색을 쓸 때는 토큰을 쓰고, SVG처럼 토큰을 못 쓰는 곳에서만 아래 hex를 직접 쓴다.

| 토큰 | 값 | 용도 |
|---|---|---|
| `--dk-ink` | `#111114` | 제목·본문·짙은 면(마무리 장표 배경, 어두운 카드) |
| `--dk-ink-sub` | `#2c2c30` | 범례 글자, 어두운 면 안의 구분선·칩 |
| `--dk-muted` | `#6b6b70` | 보조 글자, 태그, 축 라벨, 최소 기준 마커 |
| `--dk-subtle` | `#8e8e93` | 푸터 글자, 점선 연결선 |
| `--dk-soft` | `#f4f4f5` | 페이지 배경, 버튼 hover, 옅은 칩 |
| `--dk-surface-alt` | `#f7f7f9` | 카드·티어 기본 면 |
| `--dk-track` | `#ececee` | 막대 트랙(빈 부분) |
| `--dk-bar-muted` | `#c4c4c9` | 기준선·현재값 막대 |
| `--dk-line` | `#d4d4d8` | 카드 테두리, 버튼 테두리 |
| `--dk-divider` | `#e4e4e7` | 얇은 구분선, 그리드선, 슬라이드 테두리 |
| `--dk-blue` | `#0071e3` | 유일한 강조색: 목표 막대, 강조 테두리, 포커스 |
| `--dk-blue-soft` | `rgba(0,113,227,.08)` | 강조 아이콘 배경 |
| `--dk-blue-line` | `rgba(0,113,227,.32)` | 강조 아이콘 테두리 |
| `--dk-paper` | `#ffffff` | 장표 면, 흰 글자 |

SVG와 어두운 면 안에서만 쓰는 추가 값이다. 새 색을 만들지 말고 이 안에서 고른다.

| 값 | 용도 |
|---|---|
| `#66b2ff` | 어두운 면 위의 강조(마무리 장표 metric, 어두운 카드의 큰 숫자·아이콘) |
| `#93c5fd` | 어두운 면 위의 보조 강조 글자 |
| `#b8d8f8` | 강조 막대의 연파랑(마지막·목표 분기 등 한 개만) |
| `#dbeafe` | 파랑 면 위의 보조 글자 |
| `#a1a1aa` | 어두운 면 위의 보조 글자, 마무리 장표 푸터 |
| `#2c2c30` / `#222227` | 어두운 카드 안의 칩·내부 면 |
| `#1e1e24` + `#34343d` | 어두운 카드 안의 작은 내부 카드(면 + 1.2 테두리) |
| `#64748b` | 적층 막대의 세 번째 계열(파랑·잉크 다음) |
| `rgba(0,113,227,.07)` | 연한 파랑 면(강조 칩 배경, 부족분 표시) |
| `#0f0f11` | 발표 모드 페이지 배경 |

## 3. 타이포그래피

- 글꼴: `"Pretendard Variable"` (woff2 base64 임베드, SIL OFL 1.1, `font-weight:100 900`, `font-display:swap`). 폴백: `-apple-system,"Apple SD Gothic Neo",sans-serif`.
- `body.dk-deck`: `line-height:1.4`, `word-break:keep-all`, `overflow-wrap:break-word`, `font-variant-numeric:tabular-nums`, `font-feature-settings:"tnum" 1`, `-webkit-font-smoothing:antialiased`.
- 허용 굵기: 500, 550, 600, 650, 700, 730, 740, 750, 800. 그 밖의 값은 쓰지 않는다.
- 장표 안 글자 크기는 `cqw`만 쓴다. 고정 px는 툴바·도움말·노트 같은 장표 밖 크롬에만 허용한다.

| 요소 | 크기 | 굵기 | 자간 | 색 |
|---|---|---|---|---|
| 표지 `h1` | 5.15cqw | 750 | -.04em | ink |
| 차트 장표 `h2` | 3.1cqw | 730 | -.032em | ink |
| `.dk-metric` | 4.1cqw | 750 | -.04em | blue (마무리: `#66b2ff`) |
| `.dk-column h3` | 1.52cqw | 650 | -.02em | ink |
| `.dk-hbar-title` | 1.52cqw | 700 | -.02em | ink |
| `.dk-hbar-tag` | 1.16cqw | 보통 / 680(`is-target`) | | muted / ink |
| `.dk-hbar-delta` | 1.75cqw | 750 | -.025em | blue |
| `.dk-chart-legend` | 1.12cqw | 600(항목) | | ink-sub |
| `.dk-org-team-stat` | 2.02cqw | 750 | -.035em | ink |
| `.dk-impact-num b` | 1.52cqw | 730 | -.02em | ink |
| `.dk-ibody b` | 1.68cqw | 740 | -.025em | ink |
| `.dk-slide-foot` | .95cqw | 500 | | subtle |

SVG 안 글자는 viewBox 1080 기준 px로 쓴다.

| 역할 | size | weight | fill |
|---|---|---|---|
| 축 라벨 | 12.5–13 | 600 | `#6b6b70` |
| 막대 값 | 14–17 | 750 | `#111114` 또는 `#0071e3` |
| 막대 위 값(겹침 방지 halo) | 17 | 750 | + `paint-order="stroke" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"` |
| 박스 제목 | 15.5–18.5 | 750 | `#111114` / 어두운 면 `#ffffff` |
| 박스 보조 | 12.5–14.5 | 600–650 | `#6b6b70` / 어두운 면 `#a1a1aa` |
| 칩 라벨 | 12.5 | 750 | `#ffffff` (파랑·잉크 칩 위) |
| 큰 숫자(어두운 카드) | 54 | 800 | `#66b2ff` |
| 보조 단위 `tspan` | 13 | 600 | `#6b6b70` |

## 4. 프레임과 레이아웃

골격(순서 고정):

```html
<body class="dk-deck" data-mode="read" data-notes="closed">
<nav class="dk-toolbar">장표 선택 select · ← 카운터 → · 모션 재생 · 발표 모드 · 발표자 노트 · 인쇄 · PDF</nav>
<p class="dk-help">…조작 안내 1문장…</p>
<main id="dk-main">
  <article class="dk-frame" id="slide-N" data-source-id="0000N" aria-labelledby="slide-N-title">
    <section class="dk-slide dk-layout-{cover|chart|closing}">
      <header class="dk-slide-head">…</header>
      <div class="dk-content">…시각 1개…</div>
      <footer class="dk-slide-foot">…</footer>
    </section>
    <details class="dk-speaker"><summary>발표자 노트와 근거 보기</summary>
      <p class="dk-speaker-prose">…</p>
      <div class="dk-source-list"><h3>근거</h3><ul><li>…</li></ul></div>
    </details>
  </article>
</main>
<div id="dk-status" class="dk-sr-only" aria-live="polite"></div>
<template id="dk-font-license">…OFL 전문…</template>
<script>…</script>
```

- `.dk-frame`: `container-type:inline-size; width:min(1280px, calc(100vw - 48px)); margin:26px auto`.
- `.dk-slide`: `aspect-ratio:16/9; padding:4.5% 5.6% 5.2%; border:1px solid var(--dk-divider); overflow:hidden`; 세로 flex.
- `.dk-slide-head`: `margin-bottom:2cqw`. `.dk-content`: `flex:1; min-height:0; flex-direction:column; justify-content:center`.
- `.dk-slide-foot`: `position:absolute; left/right:5.6%; bottom:2.1%`; 좌우 양끝 정렬.

레이아웃 세 가지:

| 레이아웃 | 헤더 | 콘텐츠 | 푸터 |
|---|---|---|---|
| `dk-layout-cover` | 로고(`.dk-cover-logo svg` 높이 2.45cqw) + `h1`(`<br>`로 2줄 허용) | `.dk-columns` 3열, 위에 `1.5px solid ink` 선, `padding-top:2.8cqw` | 조직명 텍스트 · `01 / N` |
| `dk-layout-chart` | `h2` 1줄 | 시각 1개(5절 컴포넌트 중 하나) | `.dk-foot-brand`(로고 1.25cqw + 라벨) · `NN / N` |
| `dk-layout-closing` | `h2` | `.dk-columns` 3열 | 위와 같되 글자 `#a1a1aa` |

마무리 장표는 배경·테두리가 ink, 글자 paper, `.dk-metric` `#66b2ff`, 열 구분선 `#2c2c30`, 로고 워드마크 `fill:#ffffff`.

모드: `body[data-mode="read"]`는 세로 스크롤로 전 장 표시, `body[data-mode="present"]`는 배경 `#0f0f11`에 현재 장(`.dk-frame.is-current`)만 뷰포트 중앙(`min(1280px, 100vw-40px, (100vh-96px)*16/9)`). `data-notes="open"`이면 노트 패널이 하단 48vh까지 뜬다. 760px 이하 읽기 모드는 모든 grid를 1열로 쌓고 장표를 세로 자동 높이로 푼다. 툴바의 버튼 글자는 줄바꿈하지 않고, 760px 이하에서 한 줄에 다 들어가지 않으면 장표 선택과 버튼 묶음이 줄을 나눠 쌓인다(컨트롤의 종류·순서는 같다). 읽기 모드의 현재 장은 버튼·키·목록으로 이동하면 그 장으로 고정되고, 직접 스크롤하면 툴바 아래 화면을 가장 많이 차지한 장으로 바뀐다. 이동 도착 위치는 `.dk-frame`의 `scroll-margin-top:182px`가 정한다. `html`에 `scroll-padding-top`을 두지 않는다(고정 툴바 안에서 Tab 을 누를 때마다 페이지가 밀린다).

## 5. 컴포넌트 카탈로그

로고는 `<svg LOGO/>`로 표기한다(실제는 viewBox `54 54 710 142`, 워드마크 `path.dk-logo-word` fill `#060B25`, 심볼은 그라데이션). 아이콘은 24×24 stroke 아이콘(`stroke-width:2`, round cap/join, fill none, Feather 계열)만 쓰고 이모지는 쓰지 않는다.

**`dk-columns`** — 표지·마무리 전용 3열 metric. 열마다 수치 1줄 + 설명 1줄.
```html
<div class="dk-columns dk-anim-up" style="--d:110ms">
  <section class="dk-column dk-column-1 dk-anim-up" style="--d:160ms"><p class="dk-metric">3개 · 90%</p><h3>…한 줄…</h3></section>
  <section class="dk-column dk-column-2 dk-anim-up" style="--d:260ms">…</section>
  <section class="dk-column dk-column-3 dk-anim-up" style="--d:360ms">…</section>
</div>
```

**`dk-hbar-list`** — 현재→목표 비교 가로 막대. 최대 4행. 행 = 제목 21% | 트랙 2줄 | 변화량 14%.
```html
<div class="dk-hbar-list">
  <div class="dk-hbar-row dk-anim-up" style="--d:100ms">
    <div class="dk-hbar-title">항목</div>
    <div class="dk-hbar-tracks">
      <div class="dk-hbar-line"><span class="dk-hbar-tag">현재 10건</span><div class="dk-hbar-bg"><div class="dk-hbar-fill dk-grow-x" style="width:25%;--d:170ms"></div></div></div>
      <div class="dk-hbar-line"><span class="dk-hbar-tag is-target">목표 40건</span><div class="dk-hbar-bg"><div class="dk-hbar-fill is-target dk-grow-x" style="width:100%;--d:240ms"></div></div></div>
    </div>
    <div class="dk-hbar-delta dk-anim-up" style="--d:340ms">+30건</div>
  </div>…
</div>
```

**`dk-chart-legend` + `dk-bullet-list`** — 최소·목표·도전 기준이 있는 KPI 게이지. 최대 4행. 범례는 `dk-swatch`(면) 또는 폭 3–4px 세로선.
```html
<div class="dk-chart-legend dk-anim-up" style="--d:60ms;margin-bottom:.7cqw">
  <span class="dk-legend-item"><span class="dk-swatch" style="background:var(--dk-blue)"></span>목표</span>
  <span class="dk-legend-item"><span class="dk-swatch" style="width:3px;background:var(--dk-muted)"></span>최소</span>
  <span class="dk-legend-item"><span class="dk-swatch" style="width:4px;background:var(--dk-ink)"></span>도전</span>
</div>
<div class="dk-bullet-list">
  <div class="dk-bullet-row dk-anim-up" style="--d:110ms">
    <div><div class="dk-bullet-name">지표명</div></div>
    <div class="dk-bullet-gauge" aria-hidden="true"><div class="dk-bullet-fill dk-grow-x" style="width:80%;--d:190ms"></div><div class="dk-bullet-min dk-anim-pop" style="left:60%;--d:390ms"></div><div class="dk-bullet-stretch dk-anim-pop" style="left:95%;--d:450ms"></div></div>
    <div class="dk-bullet-nums dk-anim-up" style="--d:310ms"><b>목표 80%</b>최소 60% · 도전 95%</div>
  </div>…
</div>
```

**`dk-org-wrap`** — 상단 ink 바(책임 주체 + 역할 아이콘 4개) + 팀 카드 최대 4개. 신설은 `is-new`(흰 면 + 2px 파랑 테두리, 제목 파랑).
```html
<div class="dk-org-wrap">
  <div class="dk-org-top dk-anim-up" style="--d:100ms"><div class="dk-org-top-who">…</div>
    <div class="dk-org-top-roles"><div class="dk-org-role-item"><svg viewBox="0 0 24 24">…</svg><span>역할</span></div>×4</div></div>
  <div class="dk-org-teams">
    <section class="dk-org-team dk-anim-up" style="--d:220ms"><div class="dk-org-team-head"><b>팀명</b><span>9명</span></div><div class="dk-org-team-stat">…</div><div class="dk-org-team-meta"><span>…</span><span>…</span></div></section>
    <section class="dk-org-team dk-anim-up is-new" style="--d:315ms">…</section>…
  </div>
</div>
```

**`dk-impact-wrap`** — 상하 4단 연결(사업부→그룹→팀→개인). 최대 4 tier, tier당 숫자 3개. `is-primary` 파랑 2px 테두리, `is-dark` ink 면. 단 사이에 `.dk-impact-arrow`.
```html
<div class="dk-impact-wrap">
  <div class="dk-impact-tier is-dark dk-anim-up" style="--d:100ms"><div class="dk-impact-who">…</div>
    <div class="dk-impact-nums"><div class="dk-impact-num"><b>10건</b><span>설명</span></div>×3</div></div>
  <div class="dk-impact-arrow dk-anim-up" style="--d:160ms">↓</div>
  <div class="dk-impact-tier is-primary dk-anim-up" style="--d:200ms">…</div>…
</div>
```

**`dk-igrid`** — 2×2 아이콘 카드. 카드 = 아이콘 박스 4.6cqw + 제목 b + 보조 span. 강조 1장만 `is-accent`.
```html
<div class="dk-igrid">
  <div class="dk-icard dk-anim-up" style="--d:100ms"><div class="dk-iicon"><svg viewBox="0 0 24 24">…</svg></div><div class="dk-ibody"><b>제목</b><span>보조 한 줄</span></div></div>
  <div class="dk-icard is-accent dk-anim-up" style="--d:200ms">…</div>…
</div>
```

**`dk-split-grid`** — 좌우 2단, 각 패널 제목 + 차트 1개. 오른쪽 패널은 왼쪽 구분선.
```html
<div class="dk-split-grid">
  <div class="dk-split-panel"><div class="dk-split-title">왼쪽 제목</div><svg class="dk-svg-chart" viewBox="0 0 520 340">…</svg></div>
  <div class="dk-split-panel"><div class="dk-split-title">오른쪽 제목</div>…</div>
</div>
```

**`dk-reward-strip`** — 차트 아래 3열 아이콘 pill(보상·조건 요약). 정확히 3개.
```html
<div class="dk-reward-strip">
  <div class="dk-reward-pill dk-anim-up" style="--d:600ms"><svg viewBox="0 0 24 24">…</svg><b>…</b></div>×3
</div>
```

**`dk-svg-chart-wrap`** — 범례가 필요한 차트: `.dk-chart-legend` + `svg.dk-svg-chart`(viewBox 높이 340, max-height 36.5cqw).
**`svg.dk-svg-full`** — 범례 없는 도형·차트 단독(viewBox 높이 380–425, max-height 39cqw).

## 6. SVG 차트 규칙

- viewBox 폭 1080. 높이: 범례 있는 차트 340, 일반 도형 380–392, 원형 순환도 425. `role="img"` + `aria-label` 필수.
- 그리드선 `#e4e4e7`, 굵기 1–1.2. 목표선은 파랑 점선 `stroke-dasharray="5 4"`.
- 막대: `rx` 5–6, 4개 범주일 때 폭 104–108. 면 색은 기준·현재 `#c4c4c9`/`#d4d4d8`, 중간 `#6b6b70`, 목표·강조 `#0071e3`, 짙음 `#111114`, 연파랑 강조 `#b8d8f8`(한 개만).
- 점선 연결선 `#8e8e93`, 굵기 1.4, `3 3`. 단계 간 진행 화살표는 파랑 `6 4`.
- 화살표 마커: `<marker viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#0071e3|#111114"/></marker>`. 마커 `id`는 장표 번호를 접미사로 붙여 문서 안에서 유일하게 한다(예: `arrB12`).
- 박스: `rx` 10–11, 테두리 1.8–2.2(ink 또는 blue). 기본 면 `#f7f7f9`, 강조 면 `#ffffff`+파랑 테두리, 어두운 박스 `#111114`에 칩 `#2c2c30`, 보조 글자 `#a1a1aa`.
- 칩: `rx` 6, 높이 28(어두운 카드 안 작은 칩은 `rx` 7–9).
- 꺾은선: 파랑 굵기 3, `pathLength="1"` + `class="dk-draw"`. 점은 `r` 5–5.5, 흰 면, 파랑 테두리 3.
- 막대 위 값 라벨이 막대와 겹치면 흰 halo(3절)를 쓴다. 범례 사각형은 12×12 `rx` 2.5–3.

최소 예시 — 그리드·축 라벨이 있는 4막대 차트(값은 예시):

```html
<svg class="dk-svg-full" viewBox="0 0 1080 385" role="img" aria-label="분기별 처리 건수">
  <line x1="72" y1="319" x2="1052" y2="319" stroke="#e4e4e7" stroke-width="1.2"/><text x="60" y="323" text-anchor="end" font-size="13" font-weight="600" fill="#6b6b70">0건</text>
  <line x1="72" y1="196" x2="1052" y2="196" stroke="#e4e4e7" stroke-width="1.2"/><text x="60" y="200" text-anchor="end" font-size="13" font-weight="600" fill="#6b6b70">20건</text>
  <line x1="72" y1="73" x2="1052" y2="73" stroke="#0071e3" stroke-width="1.2" stroke-dasharray="5 4"/><text x="60" y="77" text-anchor="end" font-size="13" font-weight="600" fill="#6b6b70">40건</text>
  <rect class="dk-grow-y" style="--d:120ms" x="140" y="257.5" width="108" height="61.5" rx="6" fill="#c4c4c9"/>
  <text class="dk-anim-up" style="--d:240ms" x="194" y="246" text-anchor="middle" font-size="17" font-weight="750" fill="#111114">10건</text>
  <text class="dk-anim-up" style="--d:120ms" x="194" y="343" text-anchor="middle" font-size="13.5" font-weight="700" fill="#111114">1분기</text>
  <rect class="dk-grow-y" style="--d:215ms" x="385" y="196" width="108" height="123" rx="6" fill="#c4c4c9"/>
  <text class="dk-anim-up" style="--d:335ms" x="439" y="184" text-anchor="middle" font-size="17" font-weight="750" fill="#111114">20건</text>
  <text class="dk-anim-up" style="--d:215ms" x="439" y="343" text-anchor="middle" font-size="13.5" font-weight="700" fill="#111114">2분기</text>
  <rect class="dk-grow-y" style="--d:310ms" x="630" y="134.5" width="108" height="184.5" rx="6" fill="#6b6b70"/>
  <text class="dk-anim-up" style="--d:430ms" x="684" y="122" text-anchor="middle" font-size="17" font-weight="750" fill="#111114">30건</text>
  <text class="dk-anim-up" style="--d:310ms" x="684" y="343" text-anchor="middle" font-size="13.5" font-weight="700" fill="#111114">3분기</text>
  <rect class="dk-grow-y" style="--d:405ms" x="875" y="73" width="108" height="246" rx="6" fill="#0071e3"/>
  <text class="dk-anim-up" style="--d:525ms" x="929" y="61" text-anchor="middle" font-size="17" font-weight="750" fill="#0071e3" paint-order="stroke" stroke="#ffffff" stroke-width="6" stroke-linejoin="round">40건</text>
  <text class="dk-anim-up" style="--d:405ms" x="929" y="343" text-anchor="middle" font-size="13.5" font-weight="700" fill="#111114">4분기 목표</text>
</svg>
```

## 7. 모션

| 클래스 | 효과 | 길이 | 비고 |
|---|---|---|---|
| `dk-anim-up` | 투명→불투명, 14px 위로 | 520ms | 기본. 제목·행·라벨 |
| `dk-anim-right` | 투명→불투명, 14px 오른쪽으로 | 500ms | 좌→우 흐름 도형, 연결선 |
| `dk-anim-pop` | scale .84→1 | 460ms | 점·원·마커, `transform-box:fill-box` |
| `dk-grow-y` | scaleY 0→1, 기준 아래 | 620ms | 세로 막대 |
| `dk-grow-x` | scaleX 0→1, 기준 왼쪽 | 640ms | 가로 막대·게이지 |
| `dk-draw` | stroke-dashoffset 1→0 | 740ms | 선 그리기. `pathLength="1"` 필수 |

- 공통 커브 `cubic-bezier(.22,1,.36,1)`, `animation-fill-mode:both`. 지연은 인라인 `style="--d:NNNms"`.
- 관찰된 스태거: 제목 40ms → 첫 시각 100–120ms → 이후 행·박스마다 +95–105ms → 도형의 값 라벨은 그 도형보다 +110–130ms. 표지·마무리 3열은 160/260/360ms. 한 장표의 마지막 지연은 대략 700ms 안에서 끝낸다.
- 장표 전환(발표 모드): `.dk-frame.is-current.is-entered`에 `dkSlideEnter` 380ms.
- 트리거: `body.dk-anim-ready`가 켜진 뒤 읽기 모드는 IntersectionObserver(threshold .18)가 `is-entered`를 붙이고, 발표 모드는 이동할 때마다 다시 붙인다. `R` 키 또는 "모션 재생" 버튼이 현재 장을 재생한다.
- `prefers-reduced-motion: reduce`와 인쇄에서는 모든 애니메이션·transition·opacity·transform·dashoffset을 무효화한다.

## 8. 인쇄·PDF

- `@page{size:1280px 720px;margin:0}`. 인쇄 시 `.dk-frame`은 `1280×720`, `break-after:page`, `container-type:inline-size` 유지, 마지막 장만 `break-after:auto`.
- 툴바·도움말·노트·`sr-only`는 숨기고, `.dk-slide`는 테두리 0, 애니메이션 전부 해제. 배경은 흰색으로 돌린다.
- Chrome headless `--print-to-pdf --no-pdf-header-footer`로 뽑으면 장 수만큼 960×540pt 페이지가 나온다(1280px = 960pt). `pdfinfo`로 Pages와 Page size를 확인한다.

## 9. 금지

- 아이브로우, 설명 문단, 장표 안 불릿 프로즈, 각주.
- 보라 그라데이션, 네온, glassmorphism, 그림자 장식, 배경 패턴.
- Inter / Roboto / Arial / 시스템 기본 글꼴을 1순위로 두는 것.
- `OWNER / DUE`, `HANDOFF`, `KEY TAKEAWAY` 같은 영문 SaaS 라벨.
- 이모지, 컬러 일러스트 아이콘.
- 강조색 2개 이상. 파랑 외의 채도색(초록·빨강·주황 포함).
- 장표 안 스크롤·overflow. 넘치면 장표를 나눈다.
- 외부 `<link>`, `<script src>`, CDN 글꼴, 외부 이미지 URL.
- 장표 안 고정 px 글자 크기. (SVG 내부 좌표계 px는 예외.)
- 표(`<table>`). 수치 비교는 막대·게이지·도형으로 옮긴다.
- 실명·연락처·개인정보. 역할명과 인원수로 쓴다.

## 10. 기준 자료

- 기준 덱은 2027 딜리버리 그룹 KPI 덱(HTML 20장, 2026-11)이다. 사내 업무 자료라 이 스킬에 넣지 않는다. 이 문서의 토큰·치수·마크업은 그 덱의 CSS·마크업에서 그대로 옮긴 것이다. 로고(`assets/aidp-logo.svg`, 그 덱의 원본 그대로)와 글꼴 파일은 Git 에 두지 않는 장비 로컬 자산이고 `scripts/setup_assets.py`로 준비한다. `assets/deck.css`·`assets/deck.js`는 원본에서 뷰어 조작부(읽기 모드의 현재 장 추적, 이동 도착 위치, 좁은 화면 툴바 배치)만 고쳤고, 장표 안의 토큰·치수·모션은 원본과 같다.
- 같은 시기의 AIDP 조직도 HTML은 별도 디자인(`#172b39`/`#116af8`, Apple SD Gothic Neo, 1600px 보드)이다. **덱 표준이 아니며** 색·글꼴을 덱에 가져오지 않는다.
