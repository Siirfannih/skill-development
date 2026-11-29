// check.js (r8): runs INSIDE the rendered page (render.mjs --check). Pixel-sampled geometry, no screenshot needed.
// Reads the tags Character writes (data-vox-char / data-vox-part / data-vox-crop / data-vox-touch) and data-vox-focus on props.
// Fails: (1) EDGE   head, torso, arms or hands of a figure outside the frame (legs may leave through the bottom only);
//        (2) TOUCH  a hand/arm of one figure on the head/torso/arm/hand of another (unless data-vox-touch);
//        (3) HEAD   a head covered by anything of another figure drawn later;
//        (4) FOCUS  a data-vox-focus prop (board writing area, piggy bank) more than 20 % covered by figures drawn after it.
//        (5) HERO   (r9) a data-vox-hero shape (phone screen, card) more than 15 % covered by any figure part drawn after it
//                   (the holder's own hand counts: fingers over the screen);
//        (6) FACE   (r9) a head more than 25 % covered by its OWN arms/hands/props (warn > 10 %);
//        (7) SCALE  (r9, video frame sizes only) a figure whose head is < 0.6 × the largest head (secondary figure too small; warn < 0.75),
//                   unless data-vox-extra / data-vox-crop.
// Also reports `boxes` (figure bounding boxes) so render.mjs can run harness/ramai.py (BUSY: background busier than the figure).
//        (8) CONTACT (r11) a hand given a job by an interaction solver (lib/interact.tsx <Contacts/>) does not touch its
//                   anchor in the drawn geometry (hand farther than tol px), or the prop is not under that point;
//        (9) FILL   (r11, shots) the shot's hero (data-vox-shot-hero) fills less of the frame height than the template asks.
// Warns: FREE = a figure that has contacts but one hand without a job (rest/hold/point it, or say why it hangs);
// Warns: a figure's torso more than 50 % covered by a figure in front (depth overlap: fine for a crowd, check it reads).
(() => {
  const STEP = 4, svg = document.querySelector("svg");
  const W = svg.width.baseVal.value, H = svg.height.baseVal.value;
  const geomOf = (root, keepHero) => [...root.querySelectorAll("path,rect,circle,ellipse,polygon")].filter((e) =>
    !e.closest("clipPath") && !e.closest("defs") && getComputedStyle(e).fill !== "none" && getComputedStyle(e).display !== "none"
    && (keepHero || !e.closest("[data-vox-hero]")));
  const pt = svg.createSVGPoint();
  // r11: min/max without spreading (a close-up figure has > 100k samples: Math.min(...xs) overflows the stack)
  const mn = (a) => { let v = Infinity; for (const x of a) if (x < v) v = x; return v; };
  const mx = (a) => { let v = -Infinity; for (const x of a) if (x > v) v = x; return v; };
  const ORDER = new Map([...svg.querySelectorAll("*")].map((e, i) => [e, i]));
  const sampleSet = (els) => {
    // returns Map key -> order index of the LAST element (in document order) covering that sample
    const m = new Map();
    for (const e of els) {
      const b = e.getBoundingClientRect(); if (b.width === 0 || b.height === 0) continue;
      const inv = e.getScreenCTM().inverse(), ord = ORDER.get(e);
      for (let y = Math.floor(b.top / STEP) * STEP; y <= b.bottom; y += STEP)
        for (let x = Math.floor(b.left / STEP) * STEP; x <= b.right; x += STEP) {
          pt.x = x; pt.y = y; const q = pt.matrixTransform(inv);
          if (e.isPointInFill(q)) { const k = x + "," + y; if (!m.has(k) || m.get(k) < ord) m.set(k, ord); }
        }
    }
    return m;
  };
  const figs = new Map();
  for (const g of svg.querySelectorAll("[data-vox-char]")) {
    const n = g.getAttribute("data-vox-char");
    const f = figs.get(n) ?? { name: n, crop: false, touch: false, parts: {} };
    f.crop ||= g.hasAttribute("data-vox-crop"); f.touch ||= g.hasAttribute("data-vox-touch"); f.extra ||= g.hasAttribute("data-vox-extra");
    for (const p of g.querySelectorAll("[data-vox-part]")) {
      const k = p.getAttribute("data-vox-part");
      (f.parts[k] ??= []).push(...geomOf(p));
    }
    figs.set(n, f);
  }
  for (const f of figs.values()) for (const k in f.parts) f.parts[k] = sampleSet(f.parts[k]);
  const fails = [], warns = [];
  const keys = (m) => [...m.keys()].map((k) => k.split(",").map(Number));
  const list = [...figs.values()];
  // (1) edge
  for (const f of list) {
    if (f.crop) continue;
    for (const [k, m] of Object.entries(f.parts)) {
      const out = keys(m).filter(([x, y]) => x < 0 || x > W || (k !== "legs" && (y < 0 || y > H)));
      if (out.length > 2) fails.push(`EDGE ${f.name}: ${k} terpotong tepi frame (${out.length * STEP * STEP} px²)`);
    }
  }
  const HANDS = ["handL", "handR", "handBoth", "armL", "armR"], BODY = ["head", "torso", "armL", "armR", "handL", "handR"];
  for (const a of list) for (const b of list) {
    if (a === b) continue;
    // (2) touch
    if (!a.touch && !b.touch) for (const ha of HANDS) for (const bb of BODY) {
      const A = a.parts[ha], B = b.parts[bb]; if (!A || !B) continue;
      let n = 0; for (const k of A.keys()) if (B.has(k)) n++;
      if (n > 2) fails.push(`TOUCH ${a.name}.${ha} menyentuh ${b.name}.${bb} (${n * STEP * STEP} px²)`);
    }
    // (3) head covered by a later-drawn part of b
    const hd = a.parts.head; if (hd) {
      let n = 0;
      for (const [k, o] of hd) for (const m of Object.values(b.parts)) if (m.has(k) && m.get(k) > o) { n++; break; }
      if (n > 2) fails.push(`HEAD kepala ${a.name} tertutup ${b.name} (${n * STEP * STEP} px²)`);
    }
    const ts = a.parts.torso; if (ts && ts.size) {
      let n = 0;
      for (const [k, o] of ts) for (const m of Object.values(b.parts)) if (m.has(k) && m.get(k) > o) { n++; break; }
      if (n / ts.size > 0.5) warns.push(`DEPTH torso ${a.name} ${Math.round((100 * n) / ts.size)} % tertutup ${b.name}`);
    }
  }
  // (4) focus
  for (const e of svg.querySelectorAll("[data-vox-focus]")) {
    const fm = sampleSet(e.matches("path,rect,circle,ellipse,polygon") ? [e] : geomOf(e));
    if (!fm.size) continue;
    let n = 0;
    for (const [k, o] of fm) for (const f of list) { let hit = false; for (const m of Object.values(f.parts)) if (m.has(k) && m.get(k) > o) { hit = true; break; } if (hit) { n++; break; } }
    const r = n / fm.size;
    if (r > 0.2) fails.push(`FOCUS ${e.getAttribute("data-vox-focus")} ${Math.round(r * 100)} % tertutup tokoh`);
    else if (r > 0.08) warns.push(`FOCUS ${e.getAttribute("data-vox-focus")} ${Math.round(r * 100)} % tertutup tokoh`);
  }
  // (5) hero
  for (const e of svg.querySelectorAll("[data-vox-hero]")) {
    const fm = sampleSet(e.matches("path,rect,circle,ellipse,polygon") ? [e] : geomOf(e, true));
    if (!fm.size) continue;
    let n = 0;
    for (const [k, o] of fm) { let hit = false; for (const f of list) { for (const m of Object.values(f.parts)) if (m.has(k) && m.get(k) > o) { hit = true; break; } if (hit) break; } if (hit) n++; }
    const r = n / fm.size, name = e.getAttribute("data-vox-hero");
    if (r > 0.15) fails.push(`HERO ${name} ${Math.round(r * 100)} % tertutup tangan/tokoh`);
    else if (r > 0.05) warns.push(`HERO ${name} ${Math.round(r * 100)} % tertutup`);
  }
  // (6) face covered by own arms/hands
  for (const f of list) {
    const hd = f.parts.head; if (!hd || !hd.size) continue;
    let n = 0;
    for (const [k, o] of hd) for (const part of ["armL", "armR", "handL", "handR", "handBoth"]) { const m = f.parts[part]; if (m && m.has(k) && m.get(k) > o) { n++; break; } }
    const r = n / hd.size;
    if (r > 0.25) fails.push(`FACE kepala ${f.name} ${Math.round(r * 100)} % tertutup tangan/prop sendiri`);
    else if (r > 0.1) warns.push(`FACE kepala ${f.name} ${Math.round(r * 100)} % tertutup tangan/prop sendiri`);
  }
  // (7) scale of secondary figures (head height)
  const headH = (f) => { const ys = keys(f.parts.head ?? new Map()).map(([, y]) => y); return ys.length ? mx(ys) - mn(ys) : 0; };
  const big = Math.max(0, mx(list.map(headH)));
  // only on video frames (9:16, 16:9, 4:5, 1:1); review sheets mix figure sizes on purpose
  const video = [[1080, 1920], [1920, 1080], [1080, 1350], [1080, 1080]].some(([a, b]) => a === W && b === H);
  for (const f of list) {
    if (!video || f.crop || f.extra || !big) continue;
    const r = headH(f) / big;
    if (r < 0.6) fails.push(`SCALE ${f.name}: kepala ${Math.round(r * 100)} % dari tokoh terbesar (min 60 %)`);
    else if (r < 0.75) warns.push(`SCALE ${f.name}: kepala ${Math.round(r * 100)} % dari tokoh terbesar`);
  }
  // (8) contacts
  const assigned = new Map();
  for (const e of svg.querySelectorAll("[data-vox-contact]")) {
    const [who, side, prop, anchor, tolS] = e.getAttribute("data-vox-contact").split("|");
    const x = +e.getAttribute("cx"), y = +e.getAttribute("cy"), tol = +tolS;
    assigned.set(who + side, true);
    const f = figs.get(who);
    if (!f) { fails.push(`CONTACT ${who}: tokoh tidak ada (name salah?)`); continue; }
    const hm = f.parts["hand" + side];
    let best = 1e9;
    if (hm) for (const [k] of hm) { const [hx, hy] = k.split(",").map(Number); best = Math.min(best, Math.hypot(hx - x, hy - y)); }
    if (best > tol) fails.push(`CONTACT ${who}.hand${side} tidak menyentuh ${prop}.${anchor} (jarak ${Math.round(best)} px > ${Math.round(tol)})`);
    if (prop !== "surface") {
      // the anchor as DRAWN (marker inside the placed prop), not just any part of the prop near the hand
      let ad = 1e9;
      for (const a of svg.querySelectorAll(`[data-vox-prop="${prop}"] [data-vox-anchor="${anchor}"]`)) {
        pt.x = +a.getAttribute("cx"); pt.y = +a.getAttribute("cy"); const q = pt.matrixTransform(a.getScreenCTM());
        ad = Math.min(ad, Math.hypot(q.x - x, q.y - y));
      }
      if (ad > tol) fails.push(`CONTACT ${prop}.${anchor} tidak di titik genggam ${who}.hand${side} (${ad > 1e8 ? "anchor tidak ada" : "jarak " + Math.round(ad) + " px"})`);
    }
  }
  if (assigned.size) for (const f of list) for (const sd of ["L", "R"]) {
    if ((assigned.has(f.name + "L") || assigned.has(f.name + "R")) && !assigned.has(f.name + sd) && f.parts["hand" + sd]?.size)
      warns.push(`FREE ${f.name}.hand${sd} tanpa tugas (rest/hold/point, atau sengaja menggantung?)`);
  }
  // (9) fill: the shot hero's visible height / frame height
  const shot = svg.querySelector("[data-vox-shot]");
  if (shot) {
    const hero = shot.getAttribute("data-vox-shot-hero"), min = +shot.getAttribute("data-vox-shot-fill"), f = figs.get(hero);
    if (f && min) {
      const ys = Object.values(f.parts).flatMap((m) => keys(m).map(([, y]) => y)).filter((y) => y >= 0 && y <= H);
      const r = ys.length ? (mx(ys) - mn(ys)) / H : 0;
      if (r < min) fails.push(`FILL ${hero} mengisi ${Math.round(r * 100)} % tinggi frame (templat ${shot.getAttribute("data-vox-shot")} minta ≥ ${Math.round(min * 100)} %)`);
    }
  }
  const boxes = list.map((f) => {
    const pts = Object.values(f.parts).flatMap((m) => keys(m));
    if (!pts.length) return null;
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    return [Math.max(0, mn(xs)), Math.max(0, mn(ys)), Math.min(W, mx(xs)), Math.min(H, mx(ys))];
  }).filter(Boolean);
  // r10: crop boxes for the self-critique sheet (harness/kritik.py): every hand and every built prop, in px
  const bb = (pts) => { if (!pts.length) return null; const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]); return [mn(xs), mn(ys), mx(xs), mx(ys)]; };
  const crops = [];
  for (const f of list) for (const h of ["handL", "handR", "handBoth"]) { const b = f.parts[h] && bb(keys(f.parts[h])); if (b) crops.push({ label: `${f.name}.${h}`, kind: "hand", box: b }); }
  for (const e of svg.querySelectorAll("[data-vox-prop]")) {
    if (e.parentElement && e.parentElement.closest("[data-vox-prop]")) continue;
    const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
    crops.push({ label: e.getAttribute("data-vox-prop"), kind: "prop", box: [r.left, r.top, r.right, r.bottom] });
  }
  const pre = document.createElement("pre"); pre.id = "vox-report";
  pre.textContent = JSON.stringify({ figures: list.map((f) => f.name), boxes, crops, fails: [...new Set(fails)], warns: [...new Set(warns)] });
  document.body.appendChild(pre);
})();
