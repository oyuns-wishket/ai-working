#!/usr/bin/env python3
"""AIDP 덱 표준 빌더 — 덱 명세 JSON 하나로 단일 HTML 발표 덱을 만든다.

사용법:
  python3 build_deck.py SPEC.json -o deck.html            # 기본: 폰트 내장(약 2.8 MB)
  python3 build_deck.py SPEC.json -o deck.html --no-embed-font   # 초안용(시스템 폰트 대체)
  python3 build_deck.py --validate SPEC.json              # 명세만 검사

규격의 정본은 `references/design-system.md` 이고, 이 스크립트는 그 규격의 마크업·토큰·모션을
그대로 찍어 낸다. 사람이 손으로 쓰는 장표(`svg`·`html` 타입)도 같은 프레임 안에 들어간다.
외부 네트워크·외부 리소스를 전혀 쓰지 않는다.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"
FONT_FILE = ASSETS / "fonts" / "PretendardVariable.woff2"
FONT_LICENSE = ASSETS / "fonts" / "OFL.txt"

LAYOUTS = ("cover", "chart", "closing")
VISUALS = ("columns", "hbar", "bullet", "org", "impact", "icons", "bars", "steps", "svg", "html")
LIMITS = {"hbar": 4, "bullet": 4, "org": 4, "impact": 4, "icons": 4, "bars": 6, "steps": 5, "columns": 3}
TITLE_MAX = 40  # 장표 제목 글자 수 상한(공백 포함). 1280 프레임에서 한 줄에 들어가는 길이.

# Feather 계열 24×24 stroke 아이콘. 이모지·채움 아이콘은 쓰지 않는다.
ICONS = {
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/><line x1="14" y1="4" x2="10" y2="20"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "trend": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "check": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "award": '<circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/>',
    "briefcase": '<rect x="2" y="7" width="20" height="14" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>',
    "git": '<line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "flag": '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/>',
}

INK, INK_SUB, MUTED, SUBTLE = "#111114", "#2c2c30", "#6b6b70", "#8e8e93"
BLUE, BLUE_DARK_SURFACE, PALE_BLUE = "#0071e3", "#66b2ff", "#b8d8f8"
TRACK, BAR_MUTED, LINE, DIVIDER, SURFACE_ALT = "#ececee", "#c4c4c9", "#d4d4d8", "#e4e4e7", "#f7f7f9"
BAR_FILLS = {"muted": BAR_MUTED, "mid": MUTED, "accent": BLUE, "dark": INK, "pale": PALE_BLUE, "line": LINE}
ARROW = "M 0 1.5 L 8.5 5 L 0 8.5 z"


class SpecError(ValueError):
    pass


def esc(text) -> str:
    return html.escape(str(text), quote=True)


def text_br(text) -> str:
    """제목에 줄바꿈(\\n)만 허용한다. 그 밖의 마크업은 이스케이프한다."""
    return "<br>".join(esc(part) for part in str(text).split("\n"))


def plain(text) -> str:
    return str(text).replace("\n", " ")


def delay(ms: int) -> str:
    return f' style="--d:{int(ms)}ms"'


def icon_svg(name: str, extra_class: str = "") -> str:
    if name not in ICONS:
        raise SpecError(f"알 수 없는 아이콘 '{name}'. 사용 가능: {', '.join(sorted(ICONS))}")
    cls = f' class="{extra_class}"' if extra_class else ""
    return f'<svg{cls} viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


LOGO_GRADIENT_ID = "aidpGrad1"


class AssetError(Exception):
    """장비 로컬 자산(로고·글꼴)이 준비되지 않았다."""


def local_asset(path: Path, what: str) -> Path:
    if not path.is_file():
        raise AssetError(f"{what} 없음: {path.relative_to(SKILL_DIR)} — 이 파일은 Git 에 없다. "
                         f"python3 '{SKILL_DIR / 'scripts' / 'setup_assets.py'}' --help 로 준비한다")
    return path


def logo_svg() -> str:
    return local_asset(ASSETS / "aidp-logo.svg", "로고").read_text(encoding="utf-8").strip()


def logo_for_slide(logo: str, idx: int) -> str:
    """장표마다 로고 그라데이션 id 를 다르게 준다.

    같은 id 가 여러 장표에 있으면 url(#…) 참조는 문서의 첫 번째 것을 가리킨다. 발표 모드는 현재 장 외의 장표를
    display:none 으로 숨기므로, 2장 이후의 로고는 숨겨진 1장의 그라데이션을 참조해 심볼이 그려지지 않는다.
    """
    return logo.replace(LOGO_GRADIENT_ID, f"{LOGO_GRADIENT_ID}-s{idx}")


def number(value, field: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        raise SpecError(f"{field}: 숫자여야 한다 (받은 값: {value!r})")


def pct(value, field: str) -> float:
    v = number(value, field)
    if not 0 <= v <= 100:
        raise SpecError(f"{field}: 0~100 사이 백분율이어야 한다 (받은 값: {value!r})")
    return v


def require(obj: dict, key: str, where: str):
    if key not in obj or obj[key] in (None, "", []):
        raise SpecError(f"{where}: '{key}' 가 필요하다")
    return obj[key]


# ---------------------------------------------------------------- 시각 컴포넌트

def render_columns(cols: list, base: int = 110, where: str = "columns") -> str:
    if not 1 <= len(cols) <= 3:
        raise SpecError(f"{where}: 1~3개 열만 허용한다")
    parts = [f'<div class="dk-columns dk-anim-up"{delay(base)}>']
    for i, col in enumerate(cols, 1):
        metric = require(col, "metric", f"{where}[{i}]")
        label = require(col, "label", f"{where}[{i}]")
        parts.append(
            f'<section class="dk-column dk-column-{i} dk-anim-up"{delay(base + 50 + (i - 1) * 100)}>'
            f'<p class="dk-metric">{esc(metric)}</p><h3>{esc(label)}</h3></section>'
        )
    parts.append("</div>")
    return "".join(parts)


def render_hbar(v: dict, where: str) -> str:
    rows = require(v, "rows", where)
    if len(rows) > LIMITS["hbar"]:
        raise SpecError(f"{where}: hbar 는 최대 {LIMITS['hbar']}행")
    out = ['<div class="dk-hbar-list">']
    for i, row in enumerate(rows):
        base = 100 + i * 105
        frm, to = require(row, "from", f"{where}.rows[{i}]"), require(row, "to", f"{where}.rows[{i}]")
        out.append(
            f'<div class="dk-hbar-row dk-anim-up"{delay(base)}>'
            f'<div class="dk-hbar-title">{esc(require(row, "title", f"{where}.rows[{i}]"))}</div>'
            '<div class="dk-hbar-tracks">'
            f'<div class="dk-hbar-line"><span class="dk-hbar-tag">{esc(frm["tag"])}</span>'
            f'<div class="dk-hbar-bg"><div class="dk-hbar-fill dk-grow-x" style="width:{pct(frm["pct"], "from.pct"):.1f}%;--d:{base + 70}ms"></div></div></div>'
            f'<div class="dk-hbar-line"><span class="dk-hbar-tag is-target">{esc(to["tag"])}</span>'
            f'<div class="dk-hbar-bg"><div class="dk-hbar-fill is-target dk-grow-x" style="width:{pct(to["pct"], "to.pct"):.1f}%;--d:{base + 140}ms"></div></div></div>'
            "</div>"
            f'<div class="dk-hbar-delta dk-anim-up"{delay(base + 240)}>{esc(row.get("delta", ""))}</div>'
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def render_legend(items: list, extra_style: str = "") -> str:
    parts = [f'<div class="dk-chart-legend dk-anim-up" style="--d:60ms{extra_style}">']
    for item in items:
        kind = item.get("kind", "swatch")
        color = item.get("color", BLUE)
        if kind == "line":
            sw = f'<span class="dk-swatch-line" style="border-top:3px solid {esc(color)}"></span>'
        elif kind == "tick":
            sw = f'<span class="dk-swatch" style="width:3px;background:{esc(color)}"></span>'
        else:
            sw = f'<span class="dk-swatch" style="background:{esc(color)}"></span>'
        parts.append(f'<span class="dk-legend-item">{sw}{esc(item["label"])}</span>')
    parts.append("</div>")
    return "".join(parts)


def render_bullet(v: dict, where: str) -> str:
    rows = require(v, "rows", where)
    if len(rows) > LIMITS["bullet"]:
        raise SpecError(f"{where}: bullet 은 최대 {LIMITS['bullet']}행")
    legend = v.get("legend") or [
        {"label": "목표", "color": BLUE},
        {"label": "최소 기준", "kind": "tick", "color": MUTED},
        {"label": "도전 기준", "kind": "tick", "color": INK},
    ]
    out = ["<div>", render_legend(legend, ";margin-bottom:.7cqw"), '<div class="dk-bullet-list">']
    for i, row in enumerate(rows):
        base = 110 + i * 100
        name = require(row, "name", f"{where}.rows[{i}]")
        sub = f'<div class="dk-bullet-conv">{esc(row["sub"])}</div>' if row.get("sub") else ""
        markers = ""
        if "min" in row:
            markers += f'<div class="dk-bullet-min dk-anim-pop" style="left:{pct(row["min"], "min"):.1f}%;--d:{base + 280}ms"></div>'
        if "stretch" in row:
            markers += f'<div class="dk-bullet-stretch dk-anim-pop" style="left:{pct(row["stretch"], "stretch"):.1f}%;--d:{base + 340}ms"></div>'
        out.append(
            f'<div class="dk-bullet-row dk-anim-up"{delay(base)}>'
            f'<div><div class="dk-bullet-name">{esc(name)}</div>{sub}</div>'
            f'<div class="dk-bullet-gauge" aria-hidden="true"><div class="dk-bullet-fill dk-grow-x" style="width:{pct(row["fill"], "fill"):.1f}%;--d:{base + 80}ms"></div>{markers}</div>'
            f'<div class="dk-bullet-nums dk-anim-up"{delay(base + 200)}><b>{esc(require(row, "value", f"{where}.rows[{i}]"))}</b>{esc(row.get("value_sub", ""))}</div>'
            "</div>"
        )
    out.append("</div></div>")
    return "".join(out)


def render_org(v: dict, where: str) -> str:
    top = require(v, "top", where)
    teams = require(v, "teams", where)
    if len(teams) > LIMITS["org"]:
        raise SpecError(f"{where}: org 팀 카드는 최대 {LIMITS['org']}개")
    roles = top.get("roles", [])
    if len(roles) > 4:
        raise SpecError(f"{where}: top.roles 는 최대 4개")
    out = ['<div class="dk-org-wrap">', f'<div class="dk-org-top dk-anim-up"{delay(100)}>',
           f'<div class="dk-org-top-who">{esc(require(top, "who", where + ".top"))}</div>', '<div class="dk-org-top-roles">']
    for role in roles:
        out.append(f'<div class="dk-org-role-item">{icon_svg(role.get("icon", "check"))}<span>{esc(role["label"])}</span></div>')
    out.append("</div></div>")
    out.append('<div class="dk-org-teams">')
    for i, team in enumerate(teams):
        cls = " is-new" if team.get("new") else ""
        meta = "".join(f"<span>{esc(m)}</span>" for m in team.get("meta", [])[:2])
        out.append(
            f'<section class="dk-org-team dk-anim-up{cls}"{delay(220 + i * 95)}>'
            f'<div class="dk-org-team-head"><b>{esc(require(team, "name", where))}</b><span>{esc(team.get("count", ""))}</span></div>'
            f'<div class="dk-org-team-stat">{esc(require(team, "stat", where))}</div>'
            f'<div class="dk-org-team-meta">{meta}</div></section>'
        )
    out.append("</div></div>")
    return "".join(out)


def render_impact(v: dict, where: str) -> str:
    tiers = require(v, "tiers", where)
    if len(tiers) > LIMITS["impact"]:
        raise SpecError(f"{where}: impact 는 최대 {LIMITS['impact']}단")
    out = ['<div class="dk-impact-wrap">']
    for i, tier in enumerate(tiers):
        style = tier.get("style", "plain")
        cls = {"primary": " is-primary", "dark": " is-dark", "plain": ""}.get(style)
        if cls is None:
            raise SpecError(f"{where}.tiers[{i}].style 은 plain|primary|dark")
        nums = tier.get("nums", [])
        if not 1 <= len(nums) <= 3:
            raise SpecError(f"{where}.tiers[{i}].nums 는 1~3개")
        if i:
            out.append(f'<div class="dk-impact-arrow dk-anim-up"{delay(150 + i * 110)}>↓</div>')
        out.append(
            f'<div class="dk-impact-tier dk-anim-up{cls}"{delay(100 + i * 110)}>'
            f'<div class="dk-impact-who">{esc(require(tier, "who", where))}</div><div class="dk-impact-nums">'
            + "".join(f'<div class="dk-impact-num"><b>{esc(n["b"])}</b><span>{esc(n.get("span", ""))}</span></div>' for n in nums)
            + "</div></div>"
        )
    out.append("</div>")
    return "".join(out)


def render_icons(v: dict, where: str) -> str:
    cards = require(v, "cards", where)
    if not 2 <= len(cards) <= LIMITS["icons"]:
        raise SpecError(f"{where}: icons 카드는 2~{LIMITS['icons']}개")
    out = ['<div class="dk-igrid">']
    for i, card in enumerate(cards):
        cls = " is-accent" if card.get("accent") else ""
        out.append(
            f'<div class="dk-icard dk-anim-up{cls}"{delay(110 + i * 95)}>'
            f'<div class="dk-iicon">{icon_svg(card.get("icon", "check"))}</div>'
            f'<div class="dk-ibody"><b>{esc(require(card, "title", where))}</b><span>{esc(card.get("sub", ""))}</span></div></div>'
        )
    out.append("</div>")
    return "".join(out)


def _ticks(max_value: float, step: float):
    t, out = 0.0, []
    while t <= max_value + 1e-9:
        out.append(t)
        t += step
    return out


def _fmt_tick(value: float, unit: str) -> str:
    return (f"{value:g}") + unit


def render_bars(v: dict, where: str) -> str:
    """세로 막대 차트(+선택: 목표선, 누적 꺾은선). 명세의 숫자만 쓰고 추정하지 않는다."""
    cats = require(v, "categories", where)
    if not 2 <= len(cats) <= LIMITS["bars"]:
        raise SpecError(f"{where}: bars 범주는 2~{LIMITS['bars']}개")
    unit = v.get("unit", "")
    max_value = number(require(v, "max", where), "max")
    step = number(v.get("step", max_value / 4), "step")
    if step <= 0 or max_value <= 0:
        raise SpecError(f"{where}: max·step 은 양수")
    line = v.get("line")
    legend = v.get("legend")
    height = 340 if legend else 385
    top, base_y, left, right = (64, 286, 68, 1012) if legend else (73, 319, 72, 1052)
    if line:
        right = 1012
    plot_h = base_y - top
    n = len(cats)
    slot = (right - left) / n
    bw = min(108.0, slot * 0.44)
    out = []
    if legend:
        out.append('<div class="dk-svg-chart-wrap">' + render_legend(legend))
        out.append(f'<svg class="dk-svg-chart" viewBox="0 0 1080 {height}" role="img" aria-label="{esc(v.get("label", "세로 막대 차트"))}">')
    else:
        out.append(f'<svg class="dk-svg-full" viewBox="0 0 1080 {height}" role="img" aria-label="{esc(v.get("label", "세로 막대 차트"))}">')

    def y_of(val: float) -> float:
        return base_y - (val / max_value) * plot_h

    for t in _ticks(max_value, step):
        y = y_of(t)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="{DIVIDER}" stroke-width="1.2"/>')
        out.append(f'<text x="{left - 12}" y="{y + 4:.1f}" text-anchor="end" font-size="13" font-weight="600" fill="{MUTED}">{esc(_fmt_tick(t, unit))}</text>')
    target = v.get("target")
    if target:
        ty = y_of(number(target["value"], "target.value"))
        out.append(f'<line x1="{left}" y1="{ty:.1f}" x2="{right}" y2="{ty:.1f}" stroke="{BLUE}" stroke-width="1.2" stroke-dasharray="5 4"/>')
        if target.get("label"):
            out.append(f'<text x="{right}" y="{ty - 8:.1f}" text-anchor="end" font-size="13" font-weight="700" fill="{BLUE}">{esc(target["label"])}</text>')
    centers = []
    for i, cat in enumerate(cats):
        val = number(require(cat, "value", f"{where}.categories[{i}]"), "value")
        if val > max_value:
            raise SpecError(f"{where}.categories[{i}]: value 가 max 를 넘는다")
        cx = left + slot * (i + 0.5)
        centers.append(cx)
        x = cx - bw / 2
        y = y_of(val)
        fill = BAR_FILLS.get(cat.get("fill", "muted"))
        if fill is None:
            raise SpecError(f"{where}.categories[{i}].fill 은 {'|'.join(BAR_FILLS)}")
        d = 110 + i * 95
        out.append(f'<rect class="dk-grow-y" style="--d:{d}ms" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{base_y - y:.1f}" rx="6" fill="{fill}"/>')
        display = cat.get("display", _fmt_tick(val, unit))
        label_fill = BLUE if cat.get("fill") == "accent" else INK
        if line and base_y - y >= 34:
            # 꺾은선이 함께 있으면 막대 값은 막대 안쪽 바닥 가까이 두어 선 라벨과 겹치지 않게 한다(기준 덱과 동일).
            inside_fill = "#ffffff" if cat.get("fill") in ("accent", "dark", "mid") else INK
            out.append(f'<text class="dk-anim-up" style="--d:{d + 120}ms" x="{cx:.1f}" y="{base_y - 12}" text-anchor="middle" font-size="14" font-weight="750" fill="{inside_fill}">{esc(display)}</text>')
        else:
            out.append(
                f'<text class="dk-anim-up" style="--d:{d + 120}ms" x="{cx:.1f}" y="{y - 11:.1f}" text-anchor="middle" font-size="17" font-weight="750" fill="{label_fill}" '
                f'paint-order="stroke" stroke="#ffffff" stroke-width="6" stroke-linejoin="round">{esc(display)}</text>'
            )
        out.append(f'<text class="dk-anim-up" style="--d:{d}ms" x="{cx:.1f}" y="{base_y + 24}" text-anchor="middle" font-size="13.5" font-weight="700" fill="{INK}">{esc(require(cat, "label", where))}</text>')
        if cat.get("sub"):
            out.append(f'<text class="dk-anim-up" style="--d:{d}ms" x="{cx:.1f}" y="{base_y + 43}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{MUTED}">{esc(cat["sub"])}</text>')
    if line:
        values = line.get("values", [])
        if len(values) != n:
            raise SpecError(f"{where}.line.values 길이는 categories 와 같아야 한다")
        lmax = number(line.get("max", max_value), "line.max")
        pts = [(centers[i], base_y - (number(val, "line.values") / lmax) * plot_h) for i, val in enumerate(values)]
        for t in _ticks(lmax, number(line.get("step", lmax / 4), "line.step")):
            y = base_y - (t / lmax) * plot_h
            out.append(f'<text x="{right + 10}" y="{y + 4:.1f}" text-anchor="start" font-size="12.5" fill="{BLUE}">{esc(_fmt_tick(t, line.get("unit", unit)))}</text>')
        path = " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        out.append(f'<path class="dk-draw" style="--d:380ms" pathLength="1" d="M{path}" fill="none" stroke="{BLUE}" stroke-width="3"/>')
        labels = line.get("labels", [])
        for i, (x, y) in enumerate(pts):
            out.append(f'<circle class="dk-anim-pop" style="--d:{420 + i * 60}ms" cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#ffffff" stroke="{BLUE}" stroke-width="3"/>')
            if i < len(labels) and labels[i]:
                out.append(f'<text class="dk-anim-up" style="--d:{460 + i * 60}ms" x="{x:.1f}" y="{y - 14:.1f}" text-anchor="middle" font-size="14" font-weight="750" fill="{BLUE}">{esc(labels[i])}</text>')
    out.append("</svg>")
    if legend:
        out.append("</div>")
    return "".join(out)


STEP_STYLES = [
    {"fill": SURFACE_ALT, "stroke": LINE, "title": INK, "sub": MUTED},
    {"fill": "#ffffff", "stroke": BLUE, "title": INK, "sub": BLUE},
    {"fill": INK, "stroke": INK, "title": "#ffffff", "sub": "#a1a1aa"},
    {"fill": BLUE, "stroke": BLUE, "title": "#ffffff", "sub": "#dbeafe"},
    {"fill": INK, "stroke": INK, "title": "#ffffff", "sub": "#a1a1aa"},
]


def render_steps(v: dict, where: str, slide_no: int) -> str:
    """시간 순 계단식 상승 도형 — 단계마다 상자가 높아진다."""
    steps = require(v, "steps", where)
    if not 2 <= len(steps) <= LIMITS["steps"]:
        raise SpecError(f"{where}: steps 는 2~{LIMITS['steps']}단계")
    n = len(steps)
    gap = 18
    w = (1040 - gap * (n - 1)) / n
    base_y, min_h, max_h = 340, 108, 276
    out = [f'<svg class="dk-svg-full" viewBox="0 0 1080 380" role="img" aria-label="{esc(v.get("label", "단계별 상승 도형"))}">',
           f'<defs><marker id="stepArr{slide_no}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="{ARROW}" fill="{BLUE}"/></marker></defs>',
           f'<line x1="20" y1="{base_y}" x2="1060" y2="{base_y}" stroke="{INK}" stroke-width="2"/>']
    for i, step in enumerate(steps):
        st = STEP_STYLES[i if n > 2 else i * 3 % len(STEP_STYLES)] if n <= len(STEP_STYLES) else STEP_STYLES[i % len(STEP_STYLES)]
        h = min_h + (max_h - min_h) * (i / (n - 1))
        x = 20 + i * (w + gap)
        y = base_y - h
        cx = x + w / 2
        d = 110 + i * 115
        out.append(f'<rect class="dk-grow-y" style="--d:{d}ms" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"/>')
        out.append(f'<g class="dk-anim-up" style="--d:{d + 130}ms">')
        out.append(f'<text x="{cx:.1f}" y="{y + 46:.1f}" text-anchor="middle" font-size="18.5" font-weight="750" fill="{st["title"]}">{esc(require(step, "title", where))}</text>')
        if step.get("sub"):
            out.append(f'<text x="{cx:.1f}" y="{y + 74:.1f}" text-anchor="middle" font-size="14.5" font-weight="650" fill="{st["sub"]}">{esc(step["sub"])}</text>')
        if step.get("caption"):
            out.append(f'<text x="{cx:.1f}" y="{base_y + 28}" text-anchor="middle" font-size="15" font-weight="750" fill="{INK}">{esc(step["caption"])}</text>')
        out.append("</g>")
    x0, y0 = 20 + w * 0.11, base_y - min_h - 34
    x1, y1 = 20 + (n - 1) * (w + gap) + w / 2, base_y - max_h - 56
    out.append(f'<line class="dk-anim-right" style="--d:{110 + n * 115}ms" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{max(y1, 8):.1f}" stroke="{BLUE}" stroke-width="3" stroke-dasharray="6 4" marker-end="url(#stepArr{slide_no})"/>')
    out.append("</svg>")
    return "".join(out)


FORBIDDEN_IN_RAW = re.compile(
    r"<\s*(script|link|iframe|object|embed|style)\b|\son\w+\s*=|javascript:|"
    r"url\(\s*['\"]?(https?:|//)|(src|href|xlink:href)\s*=\s*['\"]?\s*(https?:|//|data:)",
    re.I,
)


def render_raw_svg(v: dict, where: str) -> str:
    body = require(v, "body", where)
    if FORBIDDEN_IN_RAW.search(body):
        raise SpecError(f"{where}: 외부 리소스·스크립트는 넣을 수 없다")
    vb = v.get("viewBox", "0 0 1080 392")
    if not re.fullmatch(r"0 0 1080 (3[4-9]\d|4[0-2]\d)", vb):
        raise SpecError(f"{where}: viewBox 는 '0 0 1080 H' (H 340~429) 이어야 한다")
    cls = "dk-svg-full"
    legend = v.get("legend")
    svg = f'<svg class="{"dk-svg-chart" if legend else cls}" viewBox="{esc(vb)}" role="img" aria-label="{esc(v.get("label", "도형"))}">{body}</svg>'
    return f'<div class="dk-svg-chart-wrap">{render_legend(legend)}{svg}</div>' if legend else svg


def render_raw_html(v: dict, where: str) -> str:
    body = require(v, "body", where)
    if FORBIDDEN_IN_RAW.search(body):
        raise SpecError(f"{where}: 외부 리소스·스크립트는 넣을 수 없다")
    return body


def render_visual(v: dict, where: str, slide_no: int) -> str:
    kind = require(v, "type", where)
    if kind not in VISUALS:
        raise SpecError(f"{where}: type 은 {', '.join(VISUALS)} 중 하나")
    if kind == "columns":
        return render_columns(require(v, "columns", where), where=where)
    if kind == "hbar":
        return render_hbar(v, where)
    if kind == "bullet":
        return render_bullet(v, where)
    if kind == "org":
        return render_org(v, where)
    if kind == "impact":
        return render_impact(v, where)
    if kind == "icons":
        return render_icons(v, where)
    if kind == "bars":
        return render_bars(v, where)
    if kind == "steps":
        return render_steps(v, where, slide_no)
    if kind == "svg":
        return render_raw_svg(v, where)
    return render_raw_html(v, where)


# ---------------------------------------------------------------- 장표·문서

def render_speaker(slide: dict) -> str:
    notes = slide.get("notes", "")
    sources = slide.get("sources", [])
    parts = ['<details class="dk-speaker"><summary>발표자 노트와 근거 보기</summary>']
    parts.append(f'<p class="dk-speaker-prose">{esc(notes) if notes else "발표자 노트 없음."}</p>')
    if sources:
        parts.append('<div class="dk-source-list"><h3>근거</h3><ul>' + "".join(f"<li>{esc(s)}</li>" for s in sources) + "</ul></div>")
    parts.append("</details>")
    return "".join(parts)


def render_slide(slide: dict, idx: int, total: int, deck: dict, logo: str) -> str:
    where = f"slides[{idx - 1}]"
    layout = slide.get("layout", "chart")
    if layout not in LAYOUTS:
        raise SpecError(f"{where}: layout 은 {', '.join(LAYOUTS)} 중 하나")
    title = require(slide, "title", where)
    if len(plain(title)) > TITLE_MAX:
        raise SpecError(f"{where}: 제목이 {TITLE_MAX}자를 넘는다 ({len(plain(title))}자). 한 줄로 줄인다.")
    tid = f"slide-{idx}-title"
    counter = f"{idx:02d} / {total}"
    brand = deck.get("brand", "")
    logo = logo_for_slide(logo, idx)
    if layout == "cover":
        head = (f'<header class="dk-slide-head"><div class="dk-cover-logo dk-anim-up"{delay(0)}>{logo}</div>'
                f'<h1 class="dk-anim-up"{delay(40)} id="{tid}" tabindex="-1">{text_br(title)}</h1></header>')
        content = render_columns(require(slide, "columns", where), where=where + ".columns")
        foot = f'<footer class="dk-slide-foot"><span>{esc(deck.get("org", ""))}</span><span>{counter}</span></footer>'
    else:
        head = f'<header class="dk-slide-head"><h2 class="dk-anim-up"{delay(40)} id="{tid}" tabindex="-1">{text_br(title)}</h2></header>'
        if layout == "closing":
            content = render_columns(require(slide, "columns", where), where=where + ".columns")
        else:
            content = render_visual(require(slide, "visual", where), where + ".visual", idx)
        foot = (f'<footer class="dk-slide-foot"><span class="dk-foot-brand">{logo}<span>{esc(brand)}</span></span>'
                f"<span>{counter}</span></footer>")
    return (
        f'<article class="dk-frame" id="slide-{idx}" data-source-id="{idx:05d}" aria-labelledby="{tid}">'
        f'<section class="dk-slide dk-layout-{layout}">{head}<div class="dk-content">{content}</div>{foot}</section>'
        f"{render_speaker(slide)}</article>"
    )


def font_face(embed: bool) -> str:
    if not embed:
        return ""
    data = base64.b64encode(local_asset(FONT_FILE, "글꼴").read_bytes()).decode("ascii")
    return ('@font-face{font-family:"Pretendard Variable";src:url("data:font/woff2;base64,' + data +
            '") format("woff2-variations");font-weight:100 900;font-display:swap}\n')


def build(spec: dict, embed_font: bool = True) -> str:
    title = require(spec, "title", "deck")
    slides = require(spec, "slides", "deck")
    if not 2 <= len(slides) <= 60:
        raise SpecError("deck: slides 는 2~60장")
    if slides[0].get("layout") != "cover":
        raise SpecError("deck: 첫 장표는 layout 'cover' 여야 한다")
    logo = logo_svg()
    if logo.count(LOGO_GRADIENT_ID) != 2:
        raise SpecError(f"assets/aidp-logo.svg: 그라데이션 id '{LOGO_GRADIENT_ID}' 의 선언 1개와 참조 1개가 있어야 한다")
    total = len(slides)
    frames = [render_slide(s, i, total, spec, logo) for i, s in enumerate(slides, 1)]
    options = "".join(f'<option value="{i - 1}">{i:02d} · {esc(plain(s["title"]))}</option>' for i, s in enumerate(slides, 1))
    css = (ASSETS / "deck.css").read_text(encoding="utf-8")
    js = (ASSETS / "deck.js").read_text(encoding="utf-8")
    license_block = f'<template id="dk-font-license">{esc(FONT_LICENSE.read_text(encoding="utf-8"))}</template>\n' if embed_font else ""
    font_note = "<!-- Pretendard is embedded under the SIL Open Font License, preserved at the end of this document. -->\n" if embed_font else ""
    return (
        '<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="robots" content="noindex,nofollow">\n'
        f"<title>{esc(title)}</title>\n{font_note}<style>\n{font_face(embed_font)}{css}</style>\n</head>\n"
        '<body class="dk-deck" data-mode="read" data-notes="closed">\n'
        '<nav class="dk-toolbar" aria-label="발표자료 제어">\n'
        f' <div class="dk-toolbar-group"><label for="dk-page">장표 선택</label><select id="dk-page">{options}</select></div>\n'
        ' <div class="dk-toolbar-group"><button id="dk-prev" type="button" aria-label="이전 장표">←</button>'
        f'<span id="dk-counter" class="dk-counter">1 / {total}</span><button id="dk-next" type="button" aria-label="다음 장표">→</button>'
        '<button id="dk-replay" type="button" aria-label="현재 장표 애니메이션 다시 재생">모션 재생</button>'
        '<button id="dk-mode" type="button" aria-pressed="false">발표 모드</button>'
        '<button id="dk-notes" type="button" aria-pressed="false">발표자 노트</button>'
        '<button id="dk-print" type="button">인쇄 · PDF</button></div>\n</nav>\n'
        '<p class="dk-help">좌우 방향키로 이동합니다. Home·End로 처음과 끝으로 이동하고, Esc로 발표 모드를 종료합니다. 인쇄하면 16:9 장표가 한 장씩 PDF로 저장됩니다.</p>\n'
        '<main id="dk-main">\n' + "\n".join(frames) + "\n</main>\n"
        '<div id="dk-status" class="dk-sr-only" aria-live="polite" aria-atomic="true"></div>\n'
        f"{license_block}<script>\n{js}</script>\n</body>\n</html>\n"
    )


def load_spec(path: Path) -> dict:
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SpecError(f"JSON 문법 오류: {exc}") from exc
    if not isinstance(spec, dict):
        raise SpecError("명세 최상위는 객체여야 한다")
    return spec


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", type=Path, help="덱 명세 JSON")
    parser.add_argument("-o", "--out", type=Path, help="출력 HTML 경로 (기본: 명세 옆 같은 이름 .html)")
    parser.add_argument("--no-embed-font", action="store_true", help="폰트를 내장하지 않는다(초안·용량 절약, 외부 공유 금지)")
    parser.add_argument("--validate", action="store_true", help="명세 검사만 하고 파일을 쓰지 않는다")
    args = parser.parse_args(argv)
    try:
        spec = load_spec(args.spec)
        document = build(spec, embed_font=not (args.no_embed_font or args.validate))
    except SpecError as exc:
        print(f"SPEC ERROR {exc}", file=sys.stderr)
        return 2
    except AssetError as exc:
        print(f"ASSET ERROR {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"IO ERROR {exc}", file=sys.stderr)
        return 2
    if args.validate:
        print(f"VALID {args.spec} · {len(spec['slides'])}장")
        return 0
    out = args.out or args.spec.with_suffix(".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(document, encoding="utf-8")
    size = out.stat().st_size
    print(f"BUILT {out} · {len(spec['slides'])}장 · {size / 1_048_576:.1f} MB" + ("" if not args.no_embed_font else " · 폰트 미내장(초안)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
