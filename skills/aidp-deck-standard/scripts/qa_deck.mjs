#!/usr/bin/env node
// AIDP 덱 QA — 만들어진 HTML 을 실제 브라우저(Playwright Chromium)로 열어 규격 위반을 찾는다.
//
//   node qa_deck.mjs deck.html [--pdf deck.pdf] [--shots DIR] [--all-shots]
//
// 검사 항목: 콘솔 오류, 장표 수, 장표 내부 overflow(가로·세로), 제목 2줄 초과, 폰트 로드,
// 외부 리소스(link/script/img src http) 유무, 읽기 모드 이동 카운터, 좁은 화면 툴바 겹침. 결과는 JSON 한 덩어리로 stdout 에 쓴다.
// Playwright 는 프로젝트 node_modules → 전역(npm root -g) 순으로 찾고, 없으면 종료 코드 3 으로 알린다.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { mkdirSync, existsSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);

function loadPlaywright() {
  try { return require('playwright'); } catch {}
  try {
    const root = execSync('npm root -g', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim();
    return require(join(root, 'playwright'));
  } catch {}
  return null;
}

const args = process.argv.slice(2);
if (!args.length || args[0].startsWith('--')) {
  console.error('사용법: node qa_deck.mjs deck.html [--pdf out.pdf] [--shots DIR] [--all-shots]');
  process.exit(2);
}
const file = resolve(args[0]);
const opt = (name) => { const i = args.indexOf(name); return i > -1 ? args[i + 1] : null; };
const pdfOut = opt('--pdf');
const shotsDir = opt('--shots');
const allShots = args.includes('--all-shots');
if (!existsSync(file)) { console.error(`파일 없음: ${file}`); process.exit(2); }

const playwright = loadPlaywright();
if (!playwright) {
  console.log(JSON.stringify({ ok: false, skipped: 'playwright 를 찾지 못했다(프로젝트 또는 npm -g). 설치 후 다시 실행.' }));
  process.exit(3);
}

const browser = await playwright.chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  const consoleErrors = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', (e) => consoleErrors.push(String(e)));
  await page.goto(pathToFileURL(file).href, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);

  const report = await page.evaluate(() => {
    const frames = Array.from(document.querySelectorAll('.dk-frame'));
    const problems = [];
    const external = Array.from(document.querySelectorAll('link[href^="http"],script[src],img[src^="http"],iframe')).length;
    const fontOk = document.fonts.check('16px "Pretendard Variable"');
    frames.forEach((frame, i) => {
      const slide = frame.querySelector('.dk-slide');
      const n = i + 1;
      if (!slide) { problems.push({ slide: n, kind: 'missing-slide' }); return; }
      if (slide.scrollHeight > slide.clientHeight + 1 || slide.scrollWidth > slide.clientWidth + 1) {
        problems.push({ slide: n, kind: 'overflow', scroll: [slide.scrollWidth, slide.scrollHeight], client: [slide.clientWidth, slide.clientHeight] });
      }
      const heading = slide.querySelector('h1,h2');
      if (!heading) problems.push({ slide: n, kind: 'no-title' });
      else {
        const lh = parseFloat(getComputedStyle(heading).lineHeight);
        const lines = Math.round(heading.getBoundingClientRect().height / lh);
        const limit = slide.classList.contains('dk-layout-cover') ? 2 : 1;
        if (lines > limit) problems.push({ slide: n, kind: 'title-lines', lines, limit, text: heading.textContent.trim().slice(0, 60) });
      }
      // 내용 영역 안에서 clip 되는 요소(글자 잘림) 탐지: 슬라이드 박스 밖으로 나간 자식
      const box = slide.getBoundingClientRect();
      const content = slide.querySelector('.dk-content');
      if (content) {
        const r = content.getBoundingClientRect();
        if (r.bottom > box.bottom + 1 || r.right > box.right + 1) problems.push({ slide: n, kind: 'content-outside', content: [Math.round(r.right), Math.round(r.bottom)], slide_box: [Math.round(box.right), Math.round(box.bottom)] });
      }
      const foot = slide.querySelector('.dk-slide-foot');
      if (!foot) problems.push({ slide: n, kind: 'no-footer' });
      if (!frame.querySelector('details.dk-speaker')) problems.push({ slide: n, kind: 'no-speaker-notes' });
    });
    return { frames: frames.length, external, fontOk, problems };
  });

  // 뷰어 조작부 검사 1: 읽기 모드에서 "다음"을 누를 때마다 카운터가 1씩 올라야 한다.
  // locator.click() 은 고정 툴바 버튼을 화면에 들이려고 페이지를 스스로 스크롤하므로 좌표 클릭을 쓴다.
  for (let n = 2; n <= report.frames; n++) {
    const box = await page.locator('#dk-next').boundingBox();
    await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
    await page.waitForTimeout(250);
    const got = Number((await page.textContent('#dk-counter')).split('/')[0]);
    if (got !== n) { report.problems.push({ kind: 'nav-counter', expected: n, got }); break; }
  }
  await page.keyboard.press('Home');
  await page.waitForTimeout(600);

  // 뷰어 조작부 검사 2: 좁은 화면(390px)에서 툴바 컨트롤이 서로 겹치거나 화면 밖으로 나가면 안 된다.
  const narrow = await browser.newPage({ viewport: { width: 390, height: 800 } });
  await narrow.goto(pathToFileURL(file).href, { waitUntil: 'load' });
  await narrow.evaluate(() => document.fonts.ready);
  const toolbarProblems = await narrow.evaluate(() => {
    const boxes = Array.from(document.querySelectorAll('.dk-toolbar select,.dk-toolbar button,.dk-toolbar .dk-counter')).map((el) => ({ id: el.id, r: el.getBoundingClientRect() }));
    const bad = [];
    boxes.forEach((a, i) => {
      if (a.r.left < -0.5 || a.r.right > window.innerWidth + 0.5) bad.push(a.id + ':offscreen');
      boxes.slice(i + 1).forEach((b) => {
        if (Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left) > 1 && Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top) > 1) bad.push(a.id + '×' + b.id);
      });
    });
    return bad;
  });
  await narrow.close();
  if (toolbarProblems.length) report.problems.push({ kind: 'toolbar-overlap', width: 390, items: toolbarProblems });

  report.consoleErrors = consoleErrors;
  report.ok = report.problems.length === 0 && consoleErrors.length === 0 && report.external === 0 && report.fontOk;
  report.file = file;

  if (shotsDir) {
    mkdirSync(shotsDir, { recursive: true });
    const want = new Set(allShots ? Array.from({ length: report.frames }, (_, i) => i + 1) : [1, report.frames, ...report.problems.map((p) => p.slide)]);
    report.shots = [];
    for (const n of Array.from(want).filter(Boolean).sort((a, b) => a - b)) {
      const el = page.locator(`#slide-${n} .dk-slide`);
      const out = join(shotsDir, `slide-${String(n).padStart(2, '0')}.png`);
      await el.scrollIntoViewIfNeeded();
      await page.waitForTimeout(1500); // 진입 모션(최대 약 1.2초) 완료 후 촬영
      await el.screenshot({ path: out });
      report.shots.push(out);
    }
  }
  if (pdfOut) {
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: resolve(pdfOut), preferCSSPageSize: true, printBackground: true });
    report.pdf = resolve(pdfOut);
  }
  console.log(JSON.stringify(report, null, 2));
  process.exit(report.ok ? 0 : 1);
} finally {
  await browser.close();
}
