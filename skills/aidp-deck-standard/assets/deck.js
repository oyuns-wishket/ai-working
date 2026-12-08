(function () {
  'use strict';
  const frames = Array.from(document.querySelectorAll('.dk-frame'));
  const page = document.getElementById('dk-page');
  const previous = document.getElementById('dk-prev');
  const next = document.getElementById('dk-next');
  const replay = document.getElementById('dk-replay');
  const mode = document.getElementById('dk-mode');
  const notes = document.getElementById('dk-notes');
  const counter = document.getElementById('dk-counter');
  const status = document.getElementById('dk-status');
  const toolbar = document.querySelector('.dk-toolbar');
  let current = 0;
  let presenting = false;
  let notesOpen = false;
  let held = false;
  let heldGap = 0;
  let trackQueued = false;
  document.body.classList.add('dk-anim-ready');
  function playFrame(frame) {
    if (!frame) return;
    frame.classList.remove('is-entered');
    void frame.offsetWidth;
    frame.classList.add('is-entered');
  }
  function update(announce, replayAnim) {
    frames.forEach(function (frame, index) {
      frame.classList.toggle('is-current', index === current);
    });
    if (replayAnim) playFrame(frames[current]);
    page.value = String(current);
    previous.disabled = current === 0;
    next.disabled = current === frames.length - 1;
    counter.textContent = (current + 1) + ' / ' + frames.length;
    if (announce) status.textContent = '장표 ' + (current + 1) + '. ' + frames[current].querySelector('h1,h2').textContent;
  }
  function go(index, scroll) {
    current = Math.min(frames.length - 1, Math.max(0, index));
    update(true, true);
    history.replaceState(null, '', '#slide-' + (current + 1));
    if (!presenting && scroll) moveTo(frames[current]);
  }
  function setMode(enabled) {
    presenting = enabled;
    document.body.dataset.mode = enabled ? 'present' : 'read';
    mode.setAttribute('aria-pressed', String(enabled));
    mode.textContent = enabled ? '전체 읽기' : '발표 모드';
    update(true, enabled);
    if (!enabled) moveTo(frames[current]);
  }
  function setNotes(enabled) {
    notesOpen = enabled;
    document.body.dataset.notes = enabled ? 'open' : 'closed';
    notes.setAttribute('aria-pressed', String(enabled));
    frames.forEach(function (frame) { frame.querySelector('details').open = enabled; });
  }
  previous.addEventListener('click', function () { go(current - 1, true); });
  next.addEventListener('click', function () { go(current + 1, true); });
  replay.addEventListener('click', function () { playFrame(frames[current]); });
  page.addEventListener('change', function () { go(Number(page.value), true); });
  mode.addEventListener('click', function () { setMode(!presenting); });
  notes.addEventListener('click', function () { setNotes(!notesOpen); });
  document.getElementById('dk-print').addEventListener('click', function () { window.print(); });
  document.addEventListener('keydown', function (event) {
    if (event.altKey || event.ctrlKey || event.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test(event.target.tagName)) return;
    if (event.key === 'Escape' && presenting) { event.preventDefault(); setMode(false); return; }
    if ((event.key === 'r' || event.key === 'R') && !event.repeat) { event.preventDefault(); playFrame(frames[current]); return; }
    const targets = {ArrowLeft:current - 1, ArrowRight:current + 1, PageUp:current - 1, PageDown:current + 1, Home:0, End:frames.length - 1};
    if (Object.prototype.hasOwnProperty.call(targets, event.key)) { event.preventDefault(); go(targets[event.key], true); }
  });
  if ('IntersectionObserver' in window) {
    const enterObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting && !entry.target.classList.contains('is-entered')) {
          entry.target.classList.add('is-entered');
        }
      });
    }, {threshold:0.18});
    frames.forEach(function (frame) { enterObserver.observe(frame); });
  } else {
    frames.forEach(function (frame) { frame.classList.add('is-entered'); });
  }
  // 읽기 모드의 현재 장.
  // 버튼·키·목록으로 이동하면 그 장을 현재 장으로 붙잡아 둔다(held). 붙잡지 않으면 이동 스크롤이 진행되는 동안이나,
  // 문서 끝이라 대상 장이 맨 위까지 오지 못할 때 카운터가 화면에 더 많이 보이는 다른 장으로 넘어간다.
  // 사용자가 직접 스크롤하면 놓고, 그때부터 툴바 아래 화면을 가장 많이 차지한 장을 현재 장으로 삼는다.
  function landingGap(frame) {
    const pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
    const margin = parseFloat(getComputedStyle(frame).scrollMarginTop) || 0;
    return Math.abs(frame.getBoundingClientRect().top - pad - margin);
  }
  function moveTo(frame) {
    held = true;
    heldGap = landingGap(frame);
    frame.scrollIntoView({block:'start'});
  }
  function shownShare(frame, top) {
    const rect = frame.getBoundingClientRect();
    const room = Math.max(1, window.innerHeight - top);
    const shown = Math.min(rect.bottom, window.innerHeight) - Math.max(rect.top, top);
    return Math.max(0, shown) / Math.max(1, Math.min(rect.height, room));
  }
  function track() {
    trackQueued = false;
    if (presenting || held) return;
    const top = toolbar ? toolbar.getBoundingClientRect().bottom : 0;
    let best = current;
    let bestShare = shownShare(frames[current], top);
    frames.forEach(function (frame, index) {
      const share = shownShare(frame, top);
      if (share > bestShare + 0.01) { best = index; bestShare = share; }
    });
    if (best !== current) { current = best; update(false, false); }
  }
  // 휠·터치·키·마우스 입력은 곧바로 놓는다. 툴바 컨트롤을 누르는 입력은 이동으로 이어지므로 제외한다
  // (제외하지 않으면 이동 중에 "다음"을 다시 누를 때 현재 장이 바뀐 뒤에 다음 장을 계산한다).
  function release(event) {
    const onToolbar = toolbar && toolbar.contains(event.target);
    if (onToolbar && (event.type === 'mousedown' || event.key === 'Enter' || event.key === ' ')) return;
    held = false;
  }
  ['wheel', 'touchmove', 'mousedown', 'keydown'].forEach(function (type) {
    window.addEventListener(type, release, {capture:true, passive:true});
  });
  // 입력 이벤트 없이 오는 스크롤(스크롤바 드래그, 페이지 내 찾기 등)은 위치로 가린다. 이동 스크롤은 대상 장을 도착 위치로
  // 가까이 가져가기만 하므로, 대상 장이 도착 위치에서 멀어지면 사용자의 스크롤이다.
  window.addEventListener('scroll', function () {
    if (presenting) return;
    if (held) {
      const gap = landingGap(frames[current]);
      if (gap <= heldGap + 2) { heldGap = Math.min(heldGap, gap); return; }
      held = false;
    }
    if (trackQueued) return;
    trackQueued = true;
    window.requestAnimationFrame(track);
  }, {passive:true});
  const initial = /^#slide-(\d+)$/.exec(location.hash);
  if (initial) {
    current = Math.min(frames.length - 1, Math.max(0, Number(initial[1]) - 1));
    held = true;
    heldGap = landingGap(frames[current]);
  }
  update(false, true);
  if (!held) window.requestAnimationFrame(track);
}());
