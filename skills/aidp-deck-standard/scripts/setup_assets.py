#!/usr/bin/env python3
"""AIDP 덱 표준의 장비 로컬 자산(로고·글꼴)을 준비한다.

공개 저장소에는 바이너리와 브랜드 자산을 넣지 않는다. 그래서 아래 두 파일은 Git 밖에 있고 장비마다 한 번 놓는다.

  assets/aidp-logo.svg                    AIDP 로고(브랜드 자산)
  assets/fonts/PretendardVariable.woff2   Pretendard Variable(SIL OFL 1.1)

사용법:
  python3 setup_assets.py                 # 상태만 확인 (빠진 것이 있으면 종료 코드 1)
  python3 setup_assets.py --from DIR      # 이 스킬의 다른 사본(DIR)에서 두 파일을 가져온다
  python3 setup_assets.py --logo FILE     # 로고 파일을 놓는다
  python3 setup_assets.py --fetch-font    # 고정한 판의 글꼴을 내려받는다 (네트워크 사용)

글꼴은 어디서 왔든 SHA-256 이 고정값과 같아야 놓는다. 빌더(build_deck.py)는 네트워크를 쓰지 않는다.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
LOGO = ASSETS / "aidp-logo.svg"
FONT = ASSETS / "fonts" / "PretendardVariable.woff2"
FONT_URL = ("https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/"
            "packages/pretendard/dist/web/variable/woff2/PretendardVariable.woff2")
FONT_SHA256 = "9599f12fd42fc0bce1cd50b47a0c022e108d7aa64dd0d1bb0ed44f3282d900b4"
LOGO_GRADIENT_ID = "aidpGrad1"  # build_deck.py 가 장표마다 바꿔 쓰는 그라데이션 id


class AssetError(Exception):
    pass


def check_font(data: bytes) -> None:
    if hashlib.sha256(data).hexdigest() != FONT_SHA256:
        raise AssetError("글꼴 파일이 고정한 판(Pretendard v1.3.9 Variable woff2)과 다르다")


def check_logo(text: str) -> None:
    if "<svg" not in text or text.count(LOGO_GRADIENT_ID) != 2 or "dk-logo-word" not in text:
        raise AssetError(f"로고 SVG 에 워드마크 클래스 dk-logo-word 와 그라데이션 id '{LOGO_GRADIENT_ID}' 의 "
                         "선언 1개·참조 1개가 있어야 한다")
    rest = text.replace("http://www.w3.org/", "")
    if "<script" in text.lower() or "http://" in rest or "https://" in rest:
        raise AssetError("로고 SVG 에 스크립트나 외부 주소가 있다")


def put_font(data: bytes) -> None:
    check_font(data)
    FONT.parent.mkdir(parents=True, exist_ok=True)
    FONT.write_bytes(data)


def put_logo(text: str) -> None:
    check_logo(text)
    LOGO.write_text(text, encoding="utf-8")


def status() -> list[str]:
    missing = []
    for path, check in ((LOGO, lambda p: check_logo(p.read_text(encoding="utf-8"))), (FONT, lambda p: check_font(p.read_bytes()))):
        name = str(path.relative_to(ASSETS.parent))
        if not path.is_file():
            print(f"없음   {name}")
            missing.append(name)
            continue
        try:
            check(path)
            print(f"준비됨 {name}")
        except AssetError as exc:
            print(f"문제   {name}: {exc}")
            missing.append(name)
    return missing


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="source", type=Path, help="이 스킬의 다른 사본 디렉터리(assets/ 를 가진 곳)")
    parser.add_argument("--logo", type=Path, help="로고 SVG 파일")
    parser.add_argument("--fetch-font", action="store_true", help="고정한 판의 글꼴을 내려받는다")
    args = parser.parse_args(argv)
    try:
        if args.source:
            source = args.source.expanduser() / "assets"
            if (source / "aidp-logo.svg").is_file():
                put_logo((source / "aidp-logo.svg").read_text(encoding="utf-8"))
            if (source / "fonts" / FONT.name).is_file():
                put_font((source / "fonts" / FONT.name).read_bytes())
        if args.logo:
            put_logo(args.logo.expanduser().read_text(encoding="utf-8"))
        if args.fetch_font and not (FONT.is_file() and hashlib.sha256(FONT.read_bytes()).hexdigest() == FONT_SHA256):
            with urllib.request.urlopen(FONT_URL, timeout=60) as response:  # noqa: S310 - 고정 https 주소
                put_font(response.read())
    except (AssetError, OSError) as exc:
        print(f"ASSET ERROR {exc}", file=sys.stderr)
        return 2
    return 1 if status() else 0


if __name__ == "__main__":
    sys.exit(main())
