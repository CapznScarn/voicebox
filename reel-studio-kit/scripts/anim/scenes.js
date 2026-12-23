const D = window.DATA, S = D.starts, THREE = D.three, TOTAL = D.total;
const env = t => { const i = Math.round(t * 30); return ((D.env[i] || 0) + (D.env[i - 1] || 0)) / 2; };

function txt(s, y, size, col, t, a, o = {}) {           // y = beech ki line
  if (t < a) return; const p = ease((t - a) / .22);
  c.save(); c.font = `900 ${size}px Inter`; const w = c.measureText(s).width; if (w > 900) c.font = `900 ${size * 900 / w}px Inter`;
  c.globalAlpha = p; c.textAlign = 'center'; c.textBaseline = 'middle'; c.translate(o.x || 540, y + 50 * (1 - p)); c.rotate(o.r || 0);
  c.lineJoin = 'round'; c.lineWidth = size * .2; c.strokeStyle = 'rgba(8,4,10,.92)'; c.strokeText(s, 0, 6); c.fillStyle = col; c.fillText(s, 0, 0); c.restore();
}
function led(x, y, s, str, t, col = '#ff2a2a') {
  at(x, y, s, 0, () => { box(-170, -80, 340, 160, '#1c1420', 26, 8); box(-146, -58, 292, 116, '#0a0508', 12); glow(0, 0, 240, 'rgba(255,30,30,.35)');
    c.fillStyle = col; c.font = '900 100px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; const [a, b] = str.split(':'); c.fillText(a, -86, 5); c.fillText(b, 56, 5); if (t % 1 < .6) c.fillText(':', -36, -3); });
}
function cam(z, x, y, r, t, shake = 0) { c.translate(540, 960); c.scale(z, z); c.rotate((r || 0) + sin(t * .9) * .003); c.translate(-x + sin(t * 1.3) * 4 + (rnd(t * 91) - .5) * shake, -y + sin(t * 1.7) * 4 + (rnd(t * 57) - .5) * shake); }
function moonWin(x, y, w, h, t) {
  box(x - 22, y - 22, w + 44, h + 44, '#4a3040', 8, 7); box(x, y, w, h, grad(0, y, 0, y + h, '#16224d', '#3c3a72'));
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); glow(x + w * .66, y + h * .3, w * .8, 'rgba(180,200,255,.5)'); ell(x + w * .66, y + h * .3, w * .14, w * .14, '#f4f0d8');
  for (let i = 0; i < 12; i++) ell(x + rnd(i) * w, y + rnd(i + 40) * h * .8, 2.5, 2.5, '#dfe6ff');
  for (let i = 0; i < 3; i++) ell(x + ((i * 170 + t * 16) % (w + 260)) - 130, y + h * (.25 + .2 * i), 110, 17, 'rgba(120,125,180,.45)'); c.restore();
  path(`M${x + w / 2},${y} v${h} M${x},${y + h / 2} h${w}`, null, 12, '#4a3040');
}
function curtain(x, y, h, dir, t) { const b = sin(t * 1.2) * 14; path(`M${x},${y} h${dir * 120} q${b - dir * 26},${h / 2} ${dir * 16 + b},${h} h${-dir * 136 - b}Z`, '#6b2338'); path(`M${x + dir * 40},${y + 10} q${b},${h / 2} ${b * .8},${h - 20} M${x + dir * 80},${y + 10} q${b},${h / 2} ${b},${h - 20}`, null, 5, '#451425'); }
function wall(a, b, floorY, fl) {
  c.fillStyle = grad(0, 0, 0, floorY, a, b); c.fillRect(-500, -500, 2080, floorY + 500); c.globalAlpha = .12; for (let x = -480; x < 1600; x += 90) { c.fillStyle = '#fff'; c.fillRect(x, -500, 36, floorY + 500); } c.globalAlpha = 1;
  c.fillStyle = fl; c.fillRect(-500, floorY, 2080, 1500); box(-500, floorY - 34, 2080, 34, '#2a1a2c', 0, 5);
  for (let i = -8; i < 20; i++) path(`M${540 + (i - 5.5) * 130},${floorY} L${540 + (i - 5.5) * 330},2400`, null, 4, 'rgba(0,0,0,.28)');
}

// ---- 0: sadak, scooter ----
function wheel(x, y, a) { ell(x, y, 58, 58, '#17131c', 8); ell(x, y, 32, 32, '#8b8b99', 5); for (let i = 0; i < 4; i++) path(`M${x},${y} l${Math.cos(a + i * TAU / 4) * 30},${sin(a + i * TAU / 4) * 30}`, null, 6); }
function street(t) {
  c.fillStyle = grad(0, 0, 0, 1500, '#070a20', '#1b1c48', '#4a2a58'); c.fillRect(-500, -500, 2080, 2100);
  for (let i = 0; i < 60; i++) { c.globalAlpha = .4 + .6 * Math.abs(sin(t * 2 + i)); ell(rnd(i) * 1300 - 100, rnd(i + 99) * 900, 2.6, 2.6, '#fff'); } c.globalAlpha = 1;
  glow(850, 700, 380, 'rgba(190,205,255,.5)'); ell(850, 700, 92, 92, '#f6f1d6'); ell(820, 680, 18, 18, '#ddd5b4'); ell(880, 730, 26, 26, '#ddd5b4'); ell(870, 665, 11, 11, '#ddd5b4');
  for (let i = 0; i < 4; i++) { const x = ((i * 420 + t * 30) % 1700) - 300, y = 620 + i * 60; for (const [a, b] of [[0, 0], [90, -20], [180, 6]]) ell(x + a, y + b, 110, 34, 'rgba(70,66,120,.55)'); }
  for (let i = 0; i < 11; i++) { const h = 260 + rnd(i) * 330, x = -150 + i * 130 - t * 6; box(x, 1480 - h, 124, h, '#15132f'); for (let k = 0; k < 10; k++) if (rnd(i * 20 + k) > .72) box(x + 22 + (k % 2) * 50, 1500 - h + 20 + Math.floor(k / 2) * 52, 24, 30, '#8a6a3c'); }
  box(40, 640, 560, 850, grad(40, 0, 600, 0, '#3a2c52', '#2a2042'), 0, 8); box(20, 612, 600, 40, '#4a3a64', 0, 8);
  for (let r = 0; r < 4; r++) for (let k = 0; k < 3; k++) {
    const x = 90 + k * 170, y = 700 + r * 160, lit = r == 1 && k == 1;
    if (r == 3 && k == 1) continue; box(x, y, 120, 110, lit ? '#e8a63c' : '#17163a', 4, 7);
    if (lit) { c.save(); c.beginPath(); c.rect(x, y, 120, 110); c.clip(); at(x + 64 + sin(t) * 6, y + 50, .27, 0, () => ghost({t, eye: 0})); c.restore(); glow(x + 60, y + 55, 210, 'rgba(255,170,60,.45)'); }
    path(`M${x + 60},${y} v110`, null, 6);
  }
  box(255, 1230, 130, 256, '#7c2430', 6, 8); ell(362, 1366, 8, 8, CREAM); box(205, 1190, 230, 34, '#5a4678', 0, 7); glow(320, 1240, 200, 'rgba(255,190,100,.4)');
  c.fillStyle = grad(0, 1484, 0, 1920, '#2c2a48', '#0c0b1c'); c.fillRect(-500, 1484, 2080, 900); box(-500, 1478, 2080, 24, '#55507a', 0, 5);
  for (let i = -3; i < 8; i++) box(i * 240 - 40, 1690, 130, 16, '#8b86a8', 6);
  path('M960,1490 V880 Q960,810 880,810', null, 22, '#0d0a18'); box(810, 796, 90, 30, '#0d0a18', 8);
  const p = ease(t / 2.4), x = lerp(1450, 640, p), y = 1560 + sin(t * 26) * 2.5 * (1 - p * .7), v = 1 - p;
  c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = grad(850, 820, 850, 1500, 'rgba(255,215,130,.42)', 'rgba(255,215,130,0)'); c.beginPath(); c.moveTo(815, 826); c.lineTo(895, 826); c.lineTo(1080, 1520); c.lineTo(630, 1520); c.fill();
  c.fillStyle = grad(x - 210, 0, x - 700, 0, 'rgba(255,240,180,.65)', 'rgba(255,240,180,0)'); c.beginPath(); c.moveTo(x - 200, y - 160); c.lineTo(x - 720, y - 210); c.lineTo(x - 720, y + 70); c.fill(); c.restore();
  ell(x, 1625, 250, 20, 'rgba(0,0,0,.45)');
  at(x, y, 1, -.03 * v, () => {                         // scooter + rider (left ki taraf)
    limb(30, -210, -50, -10, 130, 130, -1, 56, '#25283c'); 
    wheel(-165, 0, x * .03); wheel(170, 0, x * .03);
    path('M-190,-60 C-170,-120 -150,-200 -165,-260 L-120,-262 C-110,-180 -100,-60 -60,-36 L60,-36 C70,-110 110,-130 230,-126 C262,-60 240,-40 214,-40 C190,-84 130,-70 108,-10 L-90,-10 C-120,-10 -130,-40 -190,-60Z', '#e7b52c'); 
    box(56, -160, 170, 30, '#2a1c20', 14, 7); ell(-178, -170, 22, 28, '#fff6cf', 7); path('M-150,-262 L-96,-292', null, 15);
    box(90, -400, 200, 220, RED, 16, 8); box(90, -330, 200, 40, CREAM); 
    at(40, -520, .62, -.05 - .06 * v, () => { path('M-90,170 C-130,300 -110,470 -80,560 L110,560 C140,420 130,260 80,170Z', BOY.cloth); box(-108, 360, 236, 34, CREAM); limb(-30, 260, -215, 372, 150, 150, 1, 66, BOY.cloth, BOY.skin); head(BOY, {t, look: [-.9, .1], mood: .2}); });
    limb(40, -185, -45, -30, 120, 120, 1, 56, '#33384f'); path('M-95,-14 q0,-40 44,-40 q36,0 36,40Z', '#0d0b10');
  });
  c.strokeStyle = 'rgba(170,190,255,.3)'; c.lineWidth = 3; c.beginPath(); for (let i = 0; i < 150; i++) { const q = (rnd(i) + t * (1.5 + rnd(i + 7))) % 1, rx = rnd(i + 300) * 1300 - 60 - q * 90, ry = q * 2100 - 100; c.moveTo(rx, ry); c.lineTo(rx - 7, ry + 58); } c.stroke();
}

// ---- 1 & 12: bedroom ----
function bedroom(t, o) {
  wall('#1f2148', '#3a3266', 1420, '#33233a'); moonWin(110, 640, 270, 370, t); curtain(70, 610, 480, 1, t); curtain(425, 610, 480, -1, t + 1);
  box(700, 640, 170, 210, '#5b3c34', 4, 8); box(722, 662, 126, 166, '#8fa39a'); at(785, 740, .28, 0, () => head(HERO, {t: 1, mood: 1}));
  box(190, 900, 700, 560, '#5a3230', 60, 9); box(230, 945, 620, 480, '#74433c', 44, 6);
  if (o.behind) o.behind();
  box(270, 1160, 540, 210, '#dfe0ee', 80, 8);
  at(540, 1130 + o.dy, .92, o.tilt || 0, () => body(HERO, o.hero));
  const by = o.blanket; path(`M130,${by + 50} Q230,${by - 34} 400,${by} T680,${by} T950,${by + 50} L1010,1990 L70,1990Z`, '#7d2f49', 9);
  path(`M250,${by + 60} Q300,1600 230,1930 M520,${by + 60} Q560,1640 520,1930 M800,${by + 60} Q770,1600 850,1930`, null, 8, '#561c32'); 
  for (let i = 0; i < 9; i++) ell(180 + (i % 5) * 180, by + 140 + Math.floor(i / 5) * 200 + (i % 2) * 50, 17, 17, '#a94c66');
  if (o.hands) for (const s of [-1, 1]) for (let f = 0; f < 4; f++) ell(540 + s * 150 + (f - 1.5) * 27, by + 14, 16, 27, HERO.skin, 6);
  box(850, 1370, 330, 700, '#4a2a2a', 12, 8); led(925, 1290, .66, o.clock, t);
}
function scBed(t) {
  const u = t - S[1], p = back((u - .1) / .4);
  cam(1.05 + u * .03, 540, 980, 0, t);
  bedroom(t, {dy: 120 * (1 - p), blanket: 1470, clock: '3:00', tilt: .1 * (1 - p), hero: {t, open: clamp((u - .1) * 5, .05, 1.25), scared: u > .5, noBlink: true, brow: -1, look: [u > 1.1 ? -.9 : 0, 0], mouth: u > .3 ? .3 : 0, l: [-210, 420], r: [210, 420], sweat: u > .8 ? 1 : 0}});
  light(540, 1050, 1050, '#dfe0ff', '#1a1a44'); glow(960, 1290, 420, 'rgba(255,30,30,.28)');
}

// ---- 2: drawing room, bag haath mein ----
function room(t) { wall('#4a2f3c', '#7a4a48', 1500, '#4a2c28'); box(660, 760, 330, 744, '#3a2024', 6, 9); box(690, 790, 270, 712, '#8a4a30', 4, 7); box(725, 830, 200, 250, '#6d3822', 4, 6); box(725, 1130, 200, 300, '#6d3822', 4, 6); ell(720, 1110, 14, 14, '#e8c860', 5);
  box(90, 800, 190, 150, '#2a1a24', 4, 8); path('M100,940 l50,-70 l40,40 l36,-60 l46,90Z', '#4c7a6a', 0); path('M190,1500 V1230', null, 14); path('M120,1240 L260,1240 L225,1120 L155,1120Z', '#f0c060'); }
function scBag(t) {
  const u = t - S[2]; cam(1.04 + u * .02, 540, 1000, 0, t); room(t);
  ell(470, 1770, 230, 26, 'rgba(0,0,0,.4)');
  at(470, 970, .86, 0, () => body(HERO, {t, legs: 1, look: [-.7, u > 1.5 ? -.6 : .8], brow: u > 1 ? -.7 : 0, tilt: .07 * sin(t * 2.5), mood: -.5, r: [128 + sin(t * 16) * 12, -70, -1], l: [-215, 470], open: 1.05}));
  at(285, 1545, .8, sin(t * 3) * .07, () => bag());
  light(190, 1180, 1150, '#fff0cf', '#33203c'); glow(190, 1180, 430, 'rgba(255,190,90,.4)');
  for (let i = 0; i < 3; i++) { const a = u - .7 - i * .25; if (a > 0) at(650 + i * 85, 960 - i * 60 + sin(t * 3 + i) * 12, back(a / .3), .2 * sin(t * 2 + i), () => { c.font = '900 130px Inter'; c.textAlign = 'center'; c.lineWidth = 18; c.strokeStyle = INK; c.strokeText('?', 0, 0); c.fillStyle = '#ffd34d'; c.fillText('?', 0, 0); }); }
}

// ---- 3-4: bill close-up ----
function scBill(t) {
  const u = t - S[3], n = t - S[3] - .85, a = t - S[4] - .55, hit = Math.max(0, 1 - Math.min(n > 0 ? n : 9, a > 0 ? a : 9) * 4);
  cam(1 + u * .025 + hit * .03, 540, 980, 0, t, hit * 22); c.save(); c.translate(-250, -350); c.scale(1.4, 1.4); room(t); c.restore();
  const rd = sin(t * 5) * .5; at(540, 1010, 1.75, 0, () => body(HERO, {t, open: n > 0 ? 1.25 : 1, scared: a > 0, brow: n > 0 ? -1 : .2, look: [n > 0 && n < .5 ? 0 : rd, .85], sweat: a > 0 ? 2 : 0, l: [-400, 900], r: [400, 900]}));
  at(540, 1470, 1, sin(t * 2) * .015, () => {
    path('M-330,-240 L330,-240 L330,330 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26 l-33,-26 l-33,26Z', '#fbf3da', 9);
    c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 64px Inter'; c.fillText('BILL', 0, -180); path('M-280,-130 H280', null, 6);
    c.textAlign = 'left'; c.font = '900 46px Inter'; c.fillText('NAAM', -235, -56); c.fillText('ADDRESS', -235, 74);
    for (const [q, y] of [[n, -56], [a, 74]]) if (q > 0) at(170, y, lerp(2.2, 1, ease(q / .16)), -.05, () => { box(-118, -48, 236, 96, RED, 10, 6); c.fillStyle = '#fff'; c.font = '900 62px Inter'; c.textAlign = 'center'; c.fillText('MERA', 0, 4); });
    for (const s of [-1, 1]) for (let f = 0; f < 3; f++) ell(s * 322, -20 + f * 50, 44, 27, HERO.skin, 7);
  });
  light(540, 1150, 1100, '#fff2d8', '#2c1a38');
}

// ---- 5-6: dining table, khaali kursi ----
function chair(x, y) { box(x - 105, y, 210, 420, '#5c3324', 24, 9); box(x - 70, y + 40, 140, 90, '#3c1f18', 12, 6); box(x - 70, y + 160, 140, 90, '#3c1f18', 12, 6); }
function plate(x, y, s, t) { at(x, y, s, 0, () => { ell(0, 0, 165, 52, '#efe9dc', 8); ell(0, -6, 112, 33, '#d8cfbc', 4); path('M-90,-14 C-80,-86 80,-86 90,-14Z', '#e2a03a', 7); ell(-26, -50, 26, 16, '#b9391f', 4); ell(30, -44, 24, 15, '#b9391f', 4); ell(4, -66, 14, 7, '#4f8a3a', 3); for (let i = -1; i < 2; i++) path(`M${i * 44},-100 q${18 * sin(t * 3 + i)},-34 0,-62 q${-18 * sin(t * 3 + i)},-30 0,-56`, null, 7, 'rgba(255,255,255,.32)'); }); }
function scTable(t) {
  const u = t - S[5], v = t - S[6], sw = sin(t * 1.9) * .1, drag = io((v - .9) / .6);
  cam(1.03 + u * .012, 540, 1000, 0, t); wall('#22182e', '#3e2636', 1480, '#2c1a22');
  if (v > .5) { c.save(); c.beginPath(); c.rect(-500, 0, 2080, 1470); c.clip(); c.globalAlpha = clamp((v - .5) * 1.4) * .9; at(800, 960, .8, .06, () => ghost({t, eye: clamp(v - 1)})); c.restore(); }
  chair(800 + drag * 70, 1080); chair(300, 1080);
  at(300, 1010, .82, 0, () => body(HERO, {t, look: v > 1 ? [.95, 0] : [.5, .7], brow: v > 0 ? -.9 : -.3, open: v > 1 ? 1.25 : 1, scared: v > 1, noBlink: v > 1, mood: -.8, sweat: v > 1 ? 1 : 0, l: [-190, 540], r: [180, 540], tilt: v > 1 ? .07 : 0}));
  box(20, 1450, 1040, 74, '#8a4e30', 14, 9); box(90, 1520, 70, 460, '#5c3324', 0, 8); box(920, 1520, 70, 460, '#5c3324', 0, 8);
  if (v < 0) at(560, 1355, back((u - .2) / .3) * .95 + .001, sin(t * 2) * .02, () => bag());
  else { plate(300, 1445, back(v / .25) * .95 + .001, t); plate(800, 1445, back((v - .22) / .25) * .95 + .001, t); }
  c.save(); c.translate(540, 330); c.rotate(sw); path('M0,-900 V330', null, 9); path('M-110,400 C-100,310 100,310 110,400Z', '#d0402f', 9); ell(0, 404, 32, 26, '#fff3c0'); c.globalCompositeOperation = 'lighter'; c.fillStyle = grad(0, 400, 0, 1200, 'rgba(255,200,110,.38)', 'rgba(255,200,110,0)'); c.beginPath(); c.moveTo(-100, 402); c.lineTo(100, 402); c.lineTo(560, 1250); c.lineTo(-560, 1250); c.fill(); c.restore();
  light(540 - sw * 700, 1200, 980, '#fff1d6', '#160f2a');
}

// ---- 7: akela, bada kamra ----
function scAlone(t) {
  const u = t - S[7]; cam(1.5 - .5 * io(u / 2.4), 540, lerp(1240, 1000, io(u / 2.4)), 0, t); wall('#14152f', '#262449', 1500, '#1b1526'); moonWin(330, 700, 420, 520, t);
  const a = clamp((u - 1.5) * 3); if (a) { c.save(); c.beginPath(); c.rect(330, 700, 420, 520); c.clip(); c.globalAlpha = a; at(440, 960, .62, 0, () => ghost({t, eye: a})); c.restore(); path('M540,700 v520 M330,960 h420', null, 12, '#4a3040'); }
  curtain(290, 660, 640, 1, t); curtain(790, 660, 640, -1, t);
  c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = grad(0, 1500, 0, 1900, 'rgba(120,140,230,.3)', 'rgba(120,140,230,0)'); c.beginPath(); c.moveTo(350, 1500); c.lineTo(730, 1500); c.lineTo(900, 1920); c.lineTo(180, 1920); c.fill(); c.restore();
  box(330, 1370, 420, 170, '#3f2f5c', 36, 8); box(290, 1420, 80, 180, '#4d3a6e', 26, 8); box(710, 1420, 80, 180, '#4d3a6e', 26, 8);
  at(540, 1290, .42, 0, () => body(HERO, {t, brow: -1, mood: -1, look: [sin(t * 2.2) * .9, 0], l: [-70, 560], r: [70, 560]}));
  box(360, 1500, 360, 100, '#4d3a6e', 26, 8); for (const s of [-1, 1]) { path(`M${540 + s * 26},1510 q${s * 14},60 ${s * 6},130`, null, 48); path(`M${540 + s * 26},1510 q${s * 14},60 ${s * 6},130`, null, 36, '#5b5470'); ell(540 + s * 36, 1652, 32, 16, '#8c4a3a', 6); }
  light(540, 1330, 900, '#d5dbff', '#0a0a22');
}

// ---- 8-9: darwaza ----
function corridor(x, y, w, h, t) { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); box(x, y, w, h, grad(0, y, 0, y + h, '#b98548', '#7a4d2c')); const m = x + w / 2, n = y + h * .42; path(`M${x},${y} L${m - 50},${n - 110} V${n + 130} L${x},${y + h} M${x + w},${y} L${m + 50},${n - 110} V${n + 130} L${x + w},${y + h}`, null, 6, '#5a3420'); box(m - 50, n - 110, 100, 240, '#3a2018'); glow(m, y + 60, w * .9, 'rgba(255,220,140,.75)', .75 + .25 * sin(t * 31) * sin(t * 7)); c.restore(); }
function scDoor(t) {
  const u = t - S[8], q = t - S[9], op = io((u - .8) / .8);
  cam(1.03 + u * .012, 540, 1040, 0, t); wall('#32264a', '#5a3d58', 1560, '#38242e');
  box(560, 700, 440, 868, '#2c1820', 6, 10); corridor(596, 736, 368, 830, t);
  c.save(); c.beginPath(); c.rect(596, 600, 368, 966); c.clip(); at(782, 1000, .72, 0, () => { body(BOY, {t, legs: 1, look: [-.8, .15], mood: q > 0 ? -.2 : .5, brow: q > 1 ? -.4 : 0, l: [-150, 520], r: [150, 560]}); at(-70, 640, .95, sin(t * 2) * .04, () => bag()); }); c.restore();
  const dw = 368 * (1 - op * .88); path(`M964,736 L${964 - dw},${736 - 40 * op} V${1566 + 60 * op} L964,1566Z`, '#8a3a34', 9); if (op < .6) { ell(964 - dw + 40, 1160, 16, 16, '#e8c860', 6); path(`M${964 - dw * .82},800 H${964 - dw * .18} V1100 H${964 - dw * .82}Z M${964 - dw * .82},1190 H${964 - dw * .18} V1500 H${964 - dw * .82}Z`, null, 8, '#642522'); }
  c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = op; c.fillStyle = grad(600, 1566, 300, 1900, 'rgba(255,200,110,.4)', 'rgba(255,200,110,0)'); c.beginPath(); c.moveTo(596, 1566); c.lineTo(964, 1566); c.lineTo(820, 1980); c.lineTo(100, 1980); c.fill(); c.restore();
  ell(290, 1800, 200, 24, 'rgba(0,0,0,.45)'); const g = q > 0 ? io(q / .3) : 0;
  at(290, 1010, .84, .02 * g, () => body(HERO, {t, legs: 1, look: [.95, .05], open: 1.1, brow: q > 0 ? .5 : -.4, mouth: q > 0 ? env(t) : 0, l: [-180, 540], r: [lerp(180, 290, g), lerp(540, 330 + sin(t * 9) * 26, g), 1]}));
  light(lerp(420, 640, op), 1150, 1080, '#fff0d8', '#1c1434');
}

// ---- 10: delivery wale ka close-up ----
function scLook(t) {
  const u = t - S[10], g = io((u - .55) / .25), z = 1 + .35 * io(u / 3.2); cam(z, 540, lerp(980, 1010, z - 1), 0, t, g * 5);
  corridor(-300, -200, 1680, 2400, t);
  at(540, 1080, 1.65, g * .03, () => body(BOY, {t, look: [lerp(-.1, .85, g), lerp(.1, -.55, g)], open: 1 + .3 * g, scared: g > .5, noBlink: g > .3, brow: lerp(.1, -1, g), mood: -1, mouth: g * .28 * (u < 2.6 ? 1 : .3), sweat: g > .5 ? 3 : 0, l: [-190, 700], r: [190, 700]}));
  light(540, 1050, lerp(1250, 900, g), '#fff0dc', '#1d1030');
}

// ---- 11: peeche khadi hai ----
function scBehind(t) {
  const u = t - S[11], q = u - 1, on = q > 0, z = 1 + (on ? .1 * ease(q / .15) + q * .05 : u * .03);
  cam(z, 560, 1000, on ? -.02 : 0, t, on ? 34 * Math.max(0, 1 - q * 2) + 4 : 0);
  wall('#1a1430', '#2c1c38', 1560, '#1a1020'); moonWin(90, 720, 230, 320, t);
  if (on) glow(690, 860, 760, 'rgba(210,10,20,.8)', .7 + .3 * (rnd(Math.floor(t * 14)) > .35));
  at(705, lerp(980, 880, on ? ease(q / .25) : 0), 1.15, .05 + (on ? .1 * sin(q * 2) : 0), () => ghost({t, eye: on ? 1 : clamp(u * 1.2) * .5, grin: on ? clamp(q * .8) : 0}));
  if (!on) { c.fillStyle = 'rgba(8,5,16,.72)'; c.fillRect(-500, -500, 2080, 2900); for (const s of [-1, 1]) glow(705 + s * 61, 985, 60, 'rgba(255,20,20,.8)', clamp(u)); }
  at(400, 1290, 1.2, on ? -.03 : 0, () => body(HERO, {t, scared: true, noBlink: true, open: on ? 1.35 : 1.1, brow: -1, look: [on ? .95 : 0, on ? -.5 : 0], mouth: on ? .55 + .1 * sin(t * 40) : 0, mood: -1, sweat: 3, l: [-200, 700], r: [200, 700]}));
  if (on) { const h = ease((q - .3) / .25); if (h > 0) for (let f = 0; f < 4; f++) { const x = 530 + f * 34, y = 1575 - 10 * f; path(`M${x + 90},${y - 190} Q${x + 40},${y - 100 * h} ${x},${y + 40 * h}`, null, 30); path(`M${x + 90},${y - 190} Q${x + 40},${y - 100 * h} ${x},${y + 40 * h}`, null, 20, '#cfd8d3'); ell(x, y + 48 * h, 7, 15, '#3a0a12', 3); } }
  light(470, 1230, on ? 1150 : 760, on ? '#ffd9d9' : '#cfd3ff', on ? '#2a0612' : '#0c0a20');
}

// ---- 12: 2:59 -> 3:00 ----
function scEnd(t) {
  const u = t - S[12], q = t - THREE, hit = q > 0;
  if (q > .95) { const k = q - .95; c.fillStyle = '#14020a'; c.fillRect(0, 0, W, H); cam(1 + k * 1.1, 540, 960, 0, t, 60); glow(540, 900, 900, 'rgba(220,0,20,.9)'); at(540, 900, 3.1, .12 * sin(k * 20), () => ghost({t: t * 4, grin: 1, eye: 1})); return; }
  cam(1 + u * .035, lerp(540, 600, clamp(u / 3)), 1080, 0, t, hit ? 26 * Math.max(0, 1 - q * 2.5) : 0);
  bedroom(t, {dy: 130, blanket: 1310, hands: true, clock: hit ? '3:00' : '2:59',
    behind: () => { if (hit) at(560, lerp(1150, 850, io((q - .1) / .7)), .95, .1 * io((q - .5) / .3), () => ghost({t, eye: 1, grin: clamp(q - .4)})); },
    hero: {t, scared: true, noBlink: hit, open: hit ? 1.35 : 1.15, brow: -1, look: hit ? [0, -.9] : [sin(u * 3.2) > 0 ? .95 : -.95, 0], sweat: 2}});
  light(700, 1180, 950, hit ? '#ffc9c9' : '#cfd3ff', hit ? '#25040e' : '#0d0d2a'); glow(960, 1290, 560, 'rgba(255,20,20,.5)', hit ? 1 : .5);
}

const noise = document.createElement('canvas'); noise.width = noise.height = 256; { const n = noise.getContext('2d'), d = n.createImageData(256, 256); for (let i = 0; i < 65536; i++) { const v = rnd(i * .713) * 255; d.data.set([v, v, v, 255], i * 4); } n.putImageData(d, 0, 0); }
window.draw = i => {
  const t = i / 30; let k = -1; for (const x of S) if (t >= x - .08) k++; k = Math.max(0, k);
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.fillStyle = '#000'; c.fillRect(0, 0, W, H); c.save();
  if (k == 0) { cam(1.02 + t * .035, 540, 1000 + t * 12, 0, t); street(t); } else [0, scBed, scBag, scBill, scBill, scTable, scTable, scAlone, scDoor, scDoor, scLook, scBehind, scEnd][k](t);
  c.restore();
  c.save(); c.globalAlpha = .06; c.globalCompositeOperation = 'overlay'; c.translate(-(i * 71 % 256), -(i * 43 % 256)); c.fillStyle = c.createPattern(noise, 'repeat'); c.fillRect(0, 0, W + 256, H + 256); c.restore();
  const v = c.createRadialGradient(540, 960, 600, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.7)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
  c.fillStyle = grad(0, 0, 0, 620, 'rgba(5,3,12,.75)', 'rgba(5,3,12,0)'); c.fillRect(0, 0, W, 620);
  const Wt = '#fff', Y = '#ffd34d', R = '#ff3038', s = S;
  switch (k) {
    case 0: txt('HAR RAAT 3 BAJE', 300, 130, Y, t, -1); txt('FOOD DELIVERY?', 440, 130, Wt, t, s[0] + 1.5); break;
    case 1: txt('MAINE ORDER', 300, 140, Wt, t, s[1] - .05); txt('HI NAHI KI!', 440, 150, R, t, s[1] + .8); break;
    case 2: txt('PEHLI RAAT', 290, 84, Y, t, s[2] - .05); txt('GALAT ADDRESS?', 420, 140, Wt, t, s[2] + 1.1); break;
    case 3: txt('BILL PAR NAAM', 300, 120, Wt, t, s[3]); txt('MERA!', 440, 180, R, t, s[3] + .85); break;
    case 4: txt('ADDRESS BHI', 300, 130, Wt, t, s[4]); txt('MERA!', 440, 180, R, t, s[4] + .55); break;
    case 5: txt('DOOSRI RAAT', 290, 84, Y, t, s[5] - .05); txt('PHIR WAHI ORDER', 420, 140, Wt, t, s[5] + .7); break;
    case 6: txt('2 LOGON KA', 300, 140, Wt, t, s[6]); txt('KHANA?!', 440, 170, R, t, s[6] + .65); break;
    case 7: txt('MAIN TOH', 290, 100, Wt, t, s[7] + .15); txt('AKELE', 430, 210, R, t, s[7] + .85); txt('REHTA HOON', 560, 90, Wt, t, s[7] + 1.35); break;
    case 8: txt('TEESRI RAAT', 290, 84, Y, t, s[8] - .05); txt('MAINE POOCHA...', 420, 130, Wt, t, s[8] + 1.7); break;
    case 9: txt('“YE ORDER KARTA', 300, 120, Wt, t, s[9]); txt('KAUN HAI?”', 440, 170, Y, t, s[9] + .8); break;
    case 10: txt('USNE MERE', 300, 130, Wt, t, s[10]); txt('PEECHE DEKHA', 440, 150, R, t, s[10] + .5); break;
    case 11: if (t < s[11] + 1) txt('“WAHI...', 360, 190, Y, t, s[11]); else { txt('JO AAPKE', 275, 100, Wt, t, 0); txt('PEECHE', 420, 200, R, t, s[11] + 1.1); txt('KHADI HAI”', 560, 100, Wt, t, s[11] + 1.5); } break;
    case 12: if (t < THREE) { txt('ABHI', 290, 100, Wt, t, s[12]); txt('2:59', 450, 230, Y, t, s[12] + .4); } else if (t < THREE + .95) { txt('3:00', 330, 240, R, t, 0); txt('DING DONG!', 510, 130, Wt, t, THREE + .15); }
  }
  let near = 9; for (const x of [2, 3, 5, 7, 8, 10, 11, 12, 1]) { const d = t - (s[x] - .08); if (d >= 0) near = Math.min(near, d); }  // cut par halka dip
  if (near < .1) { c.fillStyle = `rgba(0,0,0,${.75 * (1 - near / .1)})`; c.fillRect(0, 0, W, H); }
  if (t > TOTAL - .22) { c.fillStyle = '#000'; c.fillRect(0, 0, W, H); }
};
window.jpg = (i, q = .94) => { draw(i); return cv.toDataURL('image/jpeg', q).slice(23); };
