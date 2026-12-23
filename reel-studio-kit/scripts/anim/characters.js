// Characters + drawing helpers. Sab kuch canvas par code se banta hai.
const cv = document.getElementById('c'), c = cv.getContext('2d', {alpha: false});
const W = 1080, H = 1920, INK = '#120a16', RED = '#d3141e', CREAM = '#f8e4b0';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const ease = p => 1 - (1 - clamp(p)) ** 3;
const io = p => (p = clamp(p), p * p * (3 - 2 * p));
const back = p => (p = clamp(p), 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2);
const sin = Math.sin, TAU = Math.PI * 2;
const rnd = n => { const x = sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

function at(x, y, s, r, fn) { c.save(); c.translate(x, y); c.rotate(r || 0); Array.isArray(s) ? c.scale(...s) : c.scale(s, s); fn(); c.restore(); }
function fs(fill, lw = 7, stroke = INK) { if (fill) { c.fillStyle = fill; c.fill(); } if (lw) { c.lineWidth = lw; c.strokeStyle = stroke; c.lineJoin = c.lineCap = 'round'; c.stroke(); } }
function ell(x, y, rx, ry, fill, lw = 0, rot = 0) { c.beginPath(); c.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), rot, 0, TAU); fs(fill, lw); }
function box(x, y, w, h, fill, r = 0, lw = 0) { c.beginPath(); c.roundRect(x, y, w, h, r); fs(fill, lw); }
function path(d, fill, lw = 7, stroke = INK) { const p = new Path2D(d); if (fill) { c.fillStyle = fill; c.fill(p); } if (lw) { c.lineWidth = lw; c.strokeStyle = stroke; c.lineJoin = c.lineCap = 'round'; c.stroke(p); } }
function grad(x0, y0, x1, y1, ...st) { const g = c.createLinearGradient(x0, y0, x1, y1); st.forEach((s, i) => g.addColorStop(i / (st.length - 1), s)); return g; }
function glow(x, y, r, col, a = 1, mode = 'lighter') { c.save(); c.globalCompositeOperation = mode; c.globalAlpha *= a; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore(); }
// poore scene par andhera, (x,y) ke aaspaas roshni
function light(x, y, r, inner, outer) { c.save(); c.globalCompositeOperation = 'multiply'; const g = c.createRadialGradient(x, y, r * .1, x, y, r); g.addColorStop(0, inner); g.addColorStop(1, outer); c.fillStyle = g; c.fillRect(-600, -600, W + 1200, H + 1200); c.restore(); }

// do-haddi wala haath/pair (IK): kandha -> target
function limb(x, y, tx, ty, l1, l2, bend, w, col, hand) {
  let dx = tx - x, dy = ty - y, d = Math.hypot(dx, dy); const m = l1 + l2 - 1;
  if (d > m) { tx = x + dx * m / d; ty = y + dy * m / d; d = m; }
  const a = Math.atan2(ty - y, tx - x), k = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)) * bend;
  const ex = x + Math.cos(a + k) * l1, ey = y + sin(a + k) * l1;
  if (hand) ell(tx + (tx - ex) * .1, ty + (ty - ey) * .1, w * .47, w * .43, hand, 6);
  for (const [lw, cl] of [[w + 12, INK], [w, col]]) { c.beginPath(); c.moveTo(x, y); c.lineTo(ex, ey); c.lineTo(tx, ty); c.lineWidth = lw; c.strokeStyle = cl; c.lineCap = c.lineJoin = 'round'; c.stroke(); }
  return [tx, ty];
}

const HERO = {skin: '#d49a6a', shade: '#b0744a', cloth: '#2f7f94', dark: '#205e70', hair: '#241820'};
const BOY = {skin: '#c08355', shade: '#9a623b', cloth: '#c4161f', dark: '#8f0d16', hair: '#1b1216', cap: true};

// chehra: look [-1..1], open 0..1.4, brow -1 (dukhi/dara) .. 1 (gussa), mouth 0..1
function head(p, o = {}) {
  const {look = [0, 0], open = 1, brow = 0, mouth = 0, mood = 0, sweat = 0, t = 0} = o;
  const bl = (t + (p.cap ? 1.3 : 0)) % 2.9 < .1 && !o.noBlink ? .06 : open;
  box(-44, 110, 88, 110, p.shade, 20, 7);                                             // gardan
  ell(-134, 18, 26, 36, p.skin, 7); ell(134, 18, 26, 36, p.skin, 7);                  // kaan
  path('M-132,-40 C-136,-190 136,-190 132,-40 C136,60 100,130 40,156 C15,166 -15,166 -40,156 C-100,130 -136,60 -132,-40Z', p.skin);
  c.save(); c.clip(new Path2D('M-132,-40 C-136,-190 136,-190 132,-40 C136,60 100,130 40,156 C15,166 -15,166 -40,156 C-100,130 -136,60 -132,-40Z'));
  c.globalAlpha = .45; path('M60,-200 C120,-60 110,90 0,170 L170,170 L170,-200Z', p.shade, 0); c.globalAlpha = 1; c.restore();
  const lx = look[0] * 17, ly = look[1] * 15, fx = look[0] * 9;
  for (const s of [-1, 1]) {
    const ex = s * 56 + fx, ry = 41 * bl;
    ell(ex, 38, 30, 9, 'rgba(90,30,50,.28)');                                         // thaki aankhein
    ell(ex, 0, 36, Math.max(4, ry), bl > .15 ? '#fffdf5' : p.shade, 6);
    if (bl > .15) {
      c.save(); c.beginPath(); c.ellipse(ex, 0, 33, Math.max(3, ry - 3), 0, 0, TAU); c.clip();
      const pr = o.scared ? 11 : 17; ell(ex + lx, ly, pr + 6, pr + 6, '#5a3520'); ell(ex + lx, ly, pr, pr, '#0c0608'); ell(ex + lx - 6, ly - 7, 6, 6, '#fff'); c.restore();
    }
    const by = -56 - 14 * Math.max(0, open - 1) * 3;
    c.beginPath(); c.moveTo(ex - 36 * s, by + brow * 16); c.quadraticCurveTo(ex, by - 14, ex + 36 * s, by - brow * 16); c.lineWidth = 15; c.strokeStyle = p.hair; c.lineCap = 'round'; c.stroke();
  }
  path(`M${fx - 4},22 q-18,34 4,40 q12,2 16,-4`, null, 6, p.shade);
  if (mouth > .12) { ell(fx, 105, 26 + 12 * mouth, 5 + 27 * mouth, '#4a0f18', 6); if (mouth > .35) ell(fx, 105 + 16 * mouth, 17, 9 * mouth, '#d2565c'); }
  else { c.beginPath(); c.moveTo(fx - 30, 104 - mood * 8); c.quadraticCurveTo(fx, 104 + mood * 16, fx + 30, 104 - mood * 8); c.lineWidth = 7; c.strokeStyle = INK; c.lineCap = 'round'; c.stroke(); }
  if (p.cap) {
    path('M-120,60 C-130,50 -132,20 -134,-40 L-112,-40Z', p.hair, 0); path('M120,60 C130,50 132,20 134,-40 L112,-40Z', p.hair, 0);
    path(`M${fx - 40},84 q20,-14 40,-2 q20,-12 40,2 q-20,4 -40,3 q-20,1 -40,-3Z`, p.hair, 3);           // moonchh
    path('M-146,-66 C-150,-240 150,-240 146,-66 C60,-96 -60,-96 -146,-66Z', RED);
    path('M-150,-70 C-70,-118 70,-118 150,-70 C176,-44 150,-34 120,-46 C50,-78 -50,-78 -120,-46 C-150,-34 -176,-44 -150,-70Z', '#8f0d16');
    ell(0, -146, 34, 34, CREAM, 6); c.fillStyle = RED; c.font = '900 44px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('F', 1, -144);
  } else {
    const w = sin(t * 2.2) * 5;
    path(`M-144,10 C-166,-90 -150,-176 -84,-196 C-${70},-236 ${-20 + w},-236 -6,-208 C30,-250 ${92 + w},-232 96,-196 C160,-180 166,-80 144,10 C136,-30 128,-60 112,-86 C96,-72 74,-70 58,-96 C40,-66 6,-66 -14,-98 C-34,-66 -70,-70 -84,-92 C-116,-70 -134,-40 -144,10Z`, p.hair);
    path('M-90,-160 C-60,-190 -20,-196 10,-186', null, 9, '#4a3644');
  }
  for (let i = 0; i < sweat; i++) { const q = (t * .7 + i * .37) % 1, x = [-104, 100, -84][i], y = -60 + q * 150; c.globalAlpha = 1 - q; path(`M${x},${y - 18} q15,20 0,30 q-15,-10 0,-30Z`, '#9fdcf5', 4); c.globalAlpha = 1; }
}

// sar (0,0), dhad neeche. l/r = haathon ke target
function body(p, o = {}) {
  const br = sin((o.t || 0) * 2.4) * 4;
  if (o.legs) { for (const s of [-1, 1]) { limb(s * 56, 560, s * 66 + (o.walk || 0) * s, 900, 171, 171, -s, 82, p.cap ? '#25283c' : '#5b5470'); path(`M${s * 66 - 50},930 q0,-52 50,-52 q60,0 ${s * 14 + 60},52Z`, p.cap ? '#0d0b10' : '#8c4a3a'); } }
  const l = o.l || [-190, 520], r = o.r || [190, 520], arm = (s, tg) => limb(s * 140, 248 + br, tg[0], tg[1], 170, 165, s * (tg[2] || 1), 74, p.cloth, p.skin);
  if (o.backArm) { arm(-1, l); arm(1, r); }
  path(`M-60,${178 + br} C-130,190 -186,206 -188,290 L-170,600 C-80,626 80,626 170,600 L188,290 C186,206 130,190 60,${178 + br} C30,214 -30,214 -60,${178 + br}Z`, p.cloth);
  c.globalAlpha = .5; path('M70,196 C130,300 120,480 70,612 L166,598 L184,290 C180,220 130,196 70,196Z', p.dark, 0); c.globalAlpha = 1;
  if (p.cap) { box(-182, 380, 364, 44, CREAM); path('M0,206 L0,612', null, 6); }
  else { path('M-62,180 C-90,250 90,250 62,180', p.dark); path('M-26,232 L-30,310 M26,232 L30,316', null, 7, '#e8eef0'); path('M-90,470 L90,470 L112,570 L-112,570Z', p.dark, 6); }
  if (o.behind) o.behind();
  at(0, br * .6, 1, o.tilt || 0, () => head(p, o));
  if (!o.backArm) { arm(-1, l); arm(1, r); }
}

function bag(s = 1) { path('M-56,-150 C-56,-220 56,-220 56,-150', null, 14, '#7a4a24'); path('M-120,-150 L120,-150 L106,120 L-106,120Z', '#c98a4b'); path('M40,-150 L120,-150 L106,120 L60,120Z', '#a96d35', 0); path('M-120,-150 l24,-22 l24,22 l24,-22 l24,22 l24,-22 l24,22 l24,-22 l24,22 l24,-22 l24,22', '#c98a4b', 6); ell(0, -10, 56, 56, RED, 6); c.fillStyle = CREAM; c.font = '900 74px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('?', 0, -6); }

// bhoot: safed saree, lambe baal
function ghost(o = {}) {
  const {t = 0, grin = 0, eye = 1, bodyOn = true, tilt = 0} = o, w = k => sin(t * 1.7 + k) * 14;
  path(`M-150,-60 C-190,200 ${-230 + w(0)},420 ${-200 + w(1)},720 L${200 + w(2)},720 C${230 + w(3)},420 190,200 150,-60Z`, '#07050a', 0);
  if (bodyOn) {
    path(`M-66,170 C-170,200 -210,260 -220,400 C-240,640 ${-250 + w(1)},860 ${-270 + w(2)},1050 L${-170 + w(0)},1000 L${-90 + w(3)},1070 L${10 + w(1)},1010 L${110 + w(2)},1070 L${190 + w(4)},1000 L${270 + w(2)},1050 C240,860 240,640 220,400 C210,260 170,200 66,170Z`, '#c9cdc6', 6);
    path('M-60,180 C40,330 160,420 226,470 L222,560 C120,500 -40,380 -130,204Z', '#8d1f2a', 5);
    path('M-120,440 C-130,640 -150,800 -160,960 M10,460 C0,660 10,820 0,960 M130,540 C140,700 150,820 160,940', null, 6, '#8f958f');
  }
  at(0, 0, 1, tilt, () => {
    box(-38, 100, 76, 100, '#8f9a98', 18, 5);
    path('M-118,-40 C-122,-180 122,-180 118,-40 C122,60 84,150 30,184 C12,194 -12,194 -30,184 C-84,150 -122,60 -118,-40Z', '#cfd8d3', 6);
    path('M-100,40 C-90,90 -70,120 -50,140 M100,40 C90,90 70,120 50,140', null, 9, '#93a09d');
    for (const s of [-1, 1]) {
      ell(s * 50, 4, 40, 48, '#5b5560'); ell(s * 50, 4, 31, 39, '#0a0408');
      if (eye) { glow(s * 50, 4, 75, 'rgba(255,20,20,.9)', eye); ell(s * 50, 4, 9, 9, '#ff3b30'); ell(s * 50, 4, 4, 4, '#fff'); }
      path(`M${s * 50},50 q${s * 5},30 ${s * -2},62`, null, 6, '#2a0a10');
    }
    path('M-6,40 l-8,28 M6,40 l8,28', null, 5, '#7c8886');
    const g = grin; path(`M${-34 - 42 * g},${116 - 26 * g} Q0,${120 + 22 * g} ${34 + 42 * g},${116 - 26 * g} Q0,${130 + 100 * g} ${-34 - 42 * g},${116 - 26 * g}Z`, '#1a0408', 5);
    if (g > .3) for (let i = -4; i <= 4; i++) { const x = i * 14 * g, y = 121 + 9 * g - Math.abs(i) * 4 * g; path(`M${x - 6},${y} L${x + 6},${y} L${x},${y + 24 * g}Z`, '#e6e2c8', 0); }
    path(`M0,-168 C-150,-190 -176,-40 -164,120 C-160,260 ${-190 + w(0)},420 ${-160 + w(1)},640 L${-84 + w(2)},600 C-120,400 -104,240 -100,110 C-98,0 -70,-80 0,-150Z`, '#0b080f', 5);
    path(`M0,-168 C150,-190 176,-40 164,120 C160,260 ${190 + w(3)},420 ${160 + w(1)},640 L${84 + w(4)},600 C120,400 104,240 100,110 C98,0 70,-80 0,-150Z`, '#0b080f', 5);
    path(`M-40,-140 C-70,-40 -60,60 ${-74 + w(1) * .5},190 M30,-146 C60,-60 54,20 ${70 + w(2) * .5},170 M-10,-150 C-30,-80 -20,-20 -30,40`, null, 7, '#0b080f');
    path('M-90,-110 C-120,-40 -130,40 -130,140', null, 5, '#2c2536');
  });
}
