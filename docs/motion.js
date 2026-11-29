// Hero motion for promptbisect: a row of 16 prompt revisions bisected good/bad, halving the suspect range each probe until the culprit glows red. Pointer lifts a revision, a click restarts the bisect on a new hidden culprit.
(() => {
  const hero = document.querySelector('.hero');
  if (!hero) return;
  const canvas = document.createElement('canvas');
  canvas.className = 'site-motion';
  canvas.setAttribute('aria-hidden', 'true');
  canvas.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none;border-radius:inherit';
  hero.style.position = 'relative';
  hero.style.isolation = 'isolate';
  hero.prepend(canvas);
  const ctx = canvas.getContext('2d');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const pointer = { x: 0.5, y: 0.5, inside: false };
  let w = 0, h = 0, raf = 0, visible = true, t = 0;
  const color = (name, fb) => getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fb;

  function resize() {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    w = hero.clientWidth; h = hero.clientHeight;
    canvas.width = w * dpr; canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw();
  }

  // --- subject-specific state and drawing ---
  const N = 16, STEP = 34;
  const heights = Array.from({ length: N }, () => 0.4 + Math.random() * 0.6);
  const verdict = new Array(N).fill(0); // 1 good, -1 bad, 0 untested
  let culprit = 1, lo = 0, hi = N - 1, mid = -1, step = 0, done = 0;
  function begin() { // invariant: lo is known good, hi is known bad; the culprit is the first bad revision
    culprit = 1 + Math.floor(Math.random() * (N - 1)); lo = 0; hi = N - 1; mid = -1; done = 0;
    verdict.fill(0); verdict[lo] = 1; verdict[hi] = -1; step = STEP;
  }
  begin();

  function draw() {
    const accent = color('--accent', '#f2b84b'), alt = color('--accent2', '#d9822b'), bad = color('--bad', '#f87171'), ok = color('--ok', '#34d399');
    ctx.clearRect(0, 0, w, h);
    if (step > 0 && --step === 0) {
      if (hi - lo > 1) { mid = (lo + hi) >> 1; if (mid >= culprit) hi = mid; else lo = mid; verdict[mid] = mid >= culprit ? -1 : 1; step = STEP; }
      else { mid = -1; done = 160; }
    }
    if (done > 0 && --done === 0) begin();
    const bw = Math.min((w * 0.45) / N, 22), gap = bw * 0.3, x0 = w - N * bw - 20, base = h * 0.82, maxH = h * 0.55;
    const hov = pointer.inside ? Math.floor((pointer.x * w - x0) / bw) : -1;
    for (let i = 0; i < N; i++) {
      const bh = maxH * heights[i] + (i === hov ? 8 : 0), inRange = i >= lo && i <= hi, found = done && i === hi;
      ctx.fillStyle = found || verdict[i] < 0 ? bad : verdict[i] > 0 ? ok : accent;
      ctx.globalAlpha = found ? 0.4 + 0.15 * Math.sin(t / 6) : i === hov ? 0.4 : inRange ? 0.26 : 0.09;
      ctx.fillRect(x0 + i * bw, base - bh, bw - gap, bh);
    }
    ctx.strokeStyle = alt; ctx.lineWidth = 2; ctx.globalAlpha = 0.35; // the suspect range, halving each probe
    ctx.beginPath(); ctx.moveTo(x0 + lo * bw, base + 6); ctx.lineTo(x0 + hi * bw + bw - gap, base + 6); ctx.stroke();
    if (mid >= 0) { // probe marker over the revision just tested
      const mx = x0 + mid * bw + (bw - gap) / 2, my = base - maxH * heights[mid] - 10;
      ctx.fillStyle = alt; ctx.globalAlpha = 0.45 * (step / STEP);
      ctx.beginPath(); ctx.moveTo(mx - 4, my - 6); ctx.lineTo(mx + 4, my - 6); ctx.lineTo(mx, my); ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function loop() {
    raf = 0;
    if (!visible || document.hidden || reduced.matches) return;
    t++; draw();
    raf = requestAnimationFrame(loop);
  }
  const start = () => { if (!raf) raf = requestAnimationFrame(loop); };

  hero.addEventListener('pointermove', e => {
    const b = hero.getBoundingClientRect();
    pointer.x = (e.clientX - b.left) / b.width; pointer.y = (e.clientY - b.top) / b.height; pointer.inside = true;
  });
  hero.addEventListener('pointerleave', () => { pointer.inside = false; });
  hero.addEventListener('pointerdown', () => { begin(); step = 8; if (reduced.matches) { while (!done) { step = 1; draw(); } } }); // reduced motion: jump straight to the found culprit
  new ResizeObserver(resize).observe(hero);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; start(); }).observe(hero);
  document.addEventListener('visibilitychange', start);
  reduced.addEventListener('change', () => { draw(); start(); });
  resize(); start();
})();
