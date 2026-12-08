"""aidp-deck-standard 계약 테스트.

빌더가 샘플 명세로 단일 HTML 을 만들고(외부 리소스 0), 규격 위반 명세를 거부하며, 스킬 구성 파일이 갖춰져 있는지
확인한다. 로고와 글꼴은 Git 에 없는 장비 로컬 자산이므로, 임시 사본에 자리 표시 로고를 놓고 글꼴 없이 빌드한다.
실제 자산이 있는 장비에서는 글꼴 내장 빌드도 확인한다. 브라우저가 필요한 QA(qa_deck.mjs)는 여기서 돌리지 않는다.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[1]
SAMPLE = SKILL_ROOT / "examples" / "sample-deck.json"
REAL_LOGO = SKILL_ROOT / "assets" / "aidp-logo.svg"
REAL_FONT = SKILL_ROOT / "assets" / "fonts" / "PretendardVariable.woff2"
PLACEHOLDER_LOGO = (
    '<svg viewBox="54 54 710 142" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<path class="dk-logo-word" d="M300 60h40v130h-40z" fill="#060B25"/>'
    '<rect x="60" y="60" width="130" height="130" rx="20" fill="url(#aidpGrad1)"/>'
    '<defs><linearGradient id="aidpGrad1" x1="0" y1="0" x2="1" y2="1">'
    '<stop stop-color="#0071e3"/><stop offset="1" stop-color="#66b2ff"/></linearGradient></defs></svg>'
)
_TMP = None
WORK = None  # 로컬 자산을 뺀 스킬 사본 + 자리 표시 로고


def setUpModule() -> None:
    global _TMP, WORK
    _TMP = tempfile.TemporaryDirectory()
    WORK = Path(_TMP.name) / "aidp-deck-standard"
    shutil.copytree(SKILL_ROOT, WORK, ignore=shutil.ignore_patterns("__pycache__", "tests", "*.woff2", "aidp-logo.svg"))
    (WORK / "assets" / "aidp-logo.svg").write_text(PLACEHOLDER_LOGO, encoding="utf-8")


def tearDownModule() -> None:
    _TMP.cleanup()


def run_script(root: Path, name: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(root / "scripts" / name), *args], capture_output=True, text=True)


def run_builder(*args: str) -> subprocess.CompletedProcess:
    return run_script(WORK, "build_deck.py", *args)


class DeckStandardFilesTest(unittest.TestCase):
    def test_skill_layout(self) -> None:
        for rel in (
            "SKILL.md", "agents/openai.yaml", "references/design-system.md", "references/spec.md",
            "assets/deck.css", "assets/deck.js", "assets/fonts/OFL.txt",
            "scripts/build_deck.py", "scripts/qa_deck.mjs", "scripts/setup_assets.py", "examples/sample-deck.json",
        ):
            self.assertTrue((SKILL_ROOT / rel).is_file(), rel)
        self.assertIn("SIL OPEN FONT LICENSE", (SKILL_ROOT / "assets/fonts/OFL.txt").read_text(encoding="utf-8"))

    def test_local_assets_are_ignored_by_git(self) -> None:
        """로고(브랜드 자산)와 글꼴(바이너리)은 공개 저장소에 올라가지 않는다."""
        ignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("skills/aidp-deck-standard/assets/aidp-logo.svg", ignore)
        self.assertIn("skills/aidp-deck-standard/assets/fonts/*.woff2", ignore)

    def test_assets_have_no_external_references(self) -> None:
        css = (SKILL_ROOT / "assets/deck.css").read_text(encoding="utf-8")
        js = (SKILL_ROOT / "assets/deck.js").read_text(encoding="utf-8")
        self.assertNotRegex(css, r"url\(\s*['\"]?https?:")
        self.assertNotIn("@import", css)
        self.assertNotRegex(js, r"https?://")
        self.assertIn("--dk-blue:#0071e3", css)
        self.assertIn("@page{size:1280px 720px;margin:0}", css)

    def test_viewer_chrome_guards(self) -> None:
        """뷰어 조작부 결함이 되돌아오지 않게 한다. 실제 동작은 qa_deck.mjs 가 브라우저에서 확인한다."""
        css = (SKILL_ROOT / "assets/deck.css").read_text(encoding="utf-8")
        js = (SKILL_ROOT / "assets/deck.js").read_text(encoding="utf-8")
        qa = (SKILL_ROOT / "scripts/qa_deck.mjs").read_text(encoding="utf-8")
        # html 의 scroll-padding-top 은 고정 툴바 안에서 Tab 을 누를 때마다 페이지를 밀어낸다.
        self.assertNotIn("scroll-padding-top", css)
        # 보이는 비율만으로 현재 장을 고르면 버튼·키로 이동한 직후 카운터가 다른 장으로 넘어간다.
        self.assertNotIn("intersectionRatio", js)
        self.assertIn("nav-counter", qa)
        self.assertIn("toolbar-overlap", qa)

    def test_skill_description_routes_siblings(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("aidp-document-standard", text)
        self.assertIn("make-ppt", text)

    def test_skill_links_design_workflow(self) -> None:
        """덱 스킬이 design-workflow 를 부르고, 가리키는 파일·모드 이름이 같은 저장소의 그 스킬에 실제로 있다."""
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("design-workflow", text.split("---")[1])
        self.assertIn("references/standalone-visuals.md", text)
        self.assertIn("--all-shots", text)
        workflow = SKILL_ROOT.parent / "design-workflow"
        self.assertTrue((workflow / "references" / "standalone-visuals.md").is_file())
        workflow_text = (workflow / "SKILL.md").read_text(encoding="utf-8")
        for term in ("small-feature", "rebrand", "새 표현 판정"):
            self.assertIn(term, text, term)
            self.assertIn(term, workflow_text, term)
        # design-workflow 도 덱 규격을 덱 정본으로 판정해야 두 스킬의 결론이 갈리지 않는다.
        visuals = (workflow / "references" / "standalone-visuals.md").read_text(encoding="utf-8")
        self.assertIn("## 표준 덱 스킬과 함께 쓸 때", visuals)
        self.assertIn("덱 규격은 덱 정본으로 본다", visuals)

    def test_sample_carries_no_organisation_specific_names(self) -> None:
        """예시는 지어낸 조직·수치만 쓴다. 실제 조직명이 들어오면 공개 저장소에 남는다."""
        sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
        self.assertTrue(sample["org"].startswith("샘플 조직"))
        self.assertEqual(sample["brand"], "샘플 그룹")


class DeckBuilderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sample = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def _write(self, spec: dict, tmp: str) -> Path:
        path = Path(tmp) / "spec.json"
        path.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        return path

    def test_sample_validates_without_the_font(self) -> None:
        result = run_builder("--validate", str(SAMPLE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("VALID", result.stdout)

    def test_sample_builds_single_file_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "deck.html"
            result = run_builder(str(SAMPLE), "-o", str(out), "--no-embed-font")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("폰트 미내장", result.stdout)
            self.assertLess(out.stat().st_size, 400_000)
            html = out.read_text(encoding="utf-8")
        slides = self.sample["slides"]
        self.assertEqual(html.count('<article class="dk-frame"'), len(slides))
        self.assertEqual(html.count('<details class="dk-speaker">'), len(slides))
        self.assertEqual(html.count("<script"), 1)
        self.assertNotRegex(html, r'(href|src)="https?://')
        self.assertNotRegex(html, r"<link\b")
        self.assertNotIn("data:font/woff2", html)
        self.assertIn('class="dk-slide dk-layout-cover"', html)
        self.assertIn('class="dk-slide dk-layout-closing"', html)
        self.assertIn("dk-logo-word", html)
        self.assertIn(f"1 / {len(slides)}</span>", html)
        for kind, marker in (
            ("hbar", "dk-hbar-list"), ("bullet", "dk-bullet-list"), ("org", "dk-org-wrap"),
            ("impact", "dk-impact-wrap"), ("icons", "dk-igrid"), ("bars", "dk-svg-chart-wrap"),
            ("steps", 'aria-label="단계별 상승 도형"'),
        ):
            self.assertIn(marker, html, kind)
        # 장표마다 marker id 가 유일해야 한다(같은 id 가 두 번 선언되면 화살표가 엉킨다).
        ids = re.findall(r'<marker id="([^"]+)"', html)
        self.assertEqual(len(ids), len(set(ids)), ids)
        # 문서 전체에서 id 가 유일하고, url(#…) 참조는 같은 장표 안의 id 를 가리켜야 한다. 발표 모드는 현재 장 외의
        # 장표를 숨기므로, 로고 그라데이션 id 가 장표마다 겹치면 2장 이후 로고 심볼이 그려지지 않는다.
        all_ids = re.findall(r'\sid="([^"]+)"', html)
        self.assertEqual(sorted({i for i in all_ids if all_ids.count(i) > 1}), [])
        frames = re.findall(r'<article class="dk-frame".*?</article>', html, flags=re.S)
        self.assertEqual(len(frames), len(slides))
        for frame in frames:
            local = set(re.findall(r'\sid="([^"]+)"', frame))
            for ref in re.findall(r"url\(#([^)]+)\)", frame):
                self.assertIn(ref, local, ref)

    def test_text_is_escaped(self) -> None:
        spec = copy.deepcopy(self.sample)
        spec["slides"][1]["title"] = "<b>굵게</b> & 기호"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "deck.html"
            result = run_builder(self._write(spec, tmp).as_posix(), "-o", str(out), "--no-embed-font")
            self.assertEqual(result.returncode, 0, result.stderr)
            html = out.read_text(encoding="utf-8")
        self.assertIn("&lt;b&gt;굵게&lt;/b&gt; &amp; 기호", html)
        self.assertNotIn("<b>굵게</b>", html)

    def test_rejects_spec_violations(self) -> None:
        cases = {
            "title-too-long": (lambda s: s["slides"][1].__setitem__("title", "가" * 41), "40자"),
            "hbar-5-rows": (lambda s: s["slides"][1]["visual"]["rows"].append(s["slides"][1]["visual"]["rows"][0]), "최대 4행"),
            "first-not-cover": (lambda s: s["slides"][0].__setitem__("layout", "chart"), "cover"),
            "bar-over-max": (lambda s: s["slides"][3]["visual"]["categories"][0].__setitem__("value", 9999), "max"),
            "unknown-icon": (lambda s: s["slides"][2]["visual"]["top"]["roles"][0].__setitem__("icon", "emoji"), "아이콘"),
            "unknown-visual": (lambda s: s["slides"][1]["visual"].__setitem__("type", "table"), "type"),
            "svg-script": (lambda s: s["slides"][8]["visual"].__setitem__("body", "<script>1</script>"), "외부 리소스·스크립트"),
            "svg-external-image": (lambda s: s["slides"][8]["visual"].__setitem__("body", '<image href="https://x/y.png"/>'), "외부 리소스·스크립트"),
            "svg-event-handler": (lambda s: s["slides"][8]["visual"].__setitem__("body", '<rect onload="x()"/>'), "외부 리소스·스크립트"),
            "svg-bad-viewbox": (lambda s: s["slides"][8]["visual"].__setitem__("viewBox", "0 0 800 600"), "viewBox"),
        }
        for name, (mutate, expected) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                spec = copy.deepcopy(self.sample)
                mutate(spec)
                result = run_builder("--validate", self._write(spec, tmp).as_posix())
                self.assertEqual(result.returncode, 2, name)
                self.assertIn("SPEC ERROR", result.stderr)
                self.assertIn(expected, result.stderr)


class LocalAssetTest(unittest.TestCase):
    def _copy(self, tmp: str) -> Path:
        root = Path(tmp) / "aidp-deck-standard"
        shutil.copytree(WORK, root, ignore=shutil.ignore_patterns("__pycache__"))
        return root

    def test_missing_assets_stop_the_build_with_instructions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy(tmp)
            out = Path(tmp) / "deck.html"
            font = run_script(root, "build_deck.py", str(SAMPLE), "-o", str(out))
            self.assertEqual(font.returncode, 2)
            self.assertIn("ASSET ERROR", font.stderr)
            self.assertIn("setup_assets.py", font.stderr)
            self.assertFalse(out.exists())
            (root / "assets" / "aidp-logo.svg").unlink()
            logo = run_script(root, "build_deck.py", "--validate", str(SAMPLE))
            self.assertEqual(logo.returncode, 2)
            self.assertIn("ASSET ERROR", logo.stderr)

    def test_setup_reports_and_copies_assets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy(tmp)
            status = run_script(root, "setup_assets.py")
            self.assertEqual(status.returncode, 1)
            self.assertIn("준비됨 assets/aidp-logo.svg", status.stdout)
            self.assertIn("없음   assets/fonts/PretendardVariable.woff2", status.stdout)
            (root / "assets" / "aidp-logo.svg").unlink()
            copied = run_script(root, "setup_assets.py", "--from", str(WORK))
            self.assertIn("준비됨 assets/aidp-logo.svg", copied.stdout)

    def test_setup_rejects_wrong_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = self._copy(tmp)
            bad_logo = Path(tmp) / "logo.svg"
            bad_logo.write_text('<svg><script>1</script></svg>', encoding="utf-8")
            self.assertEqual(run_script(root, "setup_assets.py", "--logo", str(bad_logo)).returncode, 2)
            source = Path(tmp) / "other" / "assets" / "fonts"
            source.mkdir(parents=True)
            (source / "PretendardVariable.woff2").write_bytes(b"wOF2 not the pinned font")
            wrong_font = run_script(root, "setup_assets.py", "--from", str(source.parents[1]))
            self.assertEqual(wrong_font.returncode, 2)
            self.assertFalse((root / "assets" / "fonts" / "PretendardVariable.woff2").exists())

    @unittest.skipUnless(REAL_LOGO.is_file() and REAL_FONT.is_file(), "장비 로컬 자산(로고·글꼴)이 준비되지 않았다")
    def test_real_assets_build_an_embedded_deck(self) -> None:
        self.assertEqual(run_script(SKILL_ROOT, "setup_assets.py").returncode, 0)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "deck.html"
            result = run_script(SKILL_ROOT, "build_deck.py", str(SAMPLE), "-o", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            html = out.read_text(encoding="utf-8")
        self.assertIn("data:font/woff2;base64,", html)
        self.assertIn('<template id="dk-font-license">', html)
        self.assertIn("dk-logo-word", html)
        self.assertNotRegex(html, r'(href|src)="https?://')


if __name__ == "__main__":
    unittest.main()
