// sinema.js: yeni karakterin kısa açılış sahnesi. Dağ, bozkır, oba
import { V, clamp, lerp, smooth, rnd, $ } from './core.js';
import { O } from './ortak.js';
import { me, tasDusur } from './savas.js';
import { evren, evrenTickGenel, evrenSahne } from './evren.js';
let s = null; const h = (x, z) => Math.max(0, O.W.yer.h(x, z));
// p: kamera, l: bakış, m: gölge ve hava merkezi; k 0..1
const SAHNE = [
  { s: 5.6, y: 'Üç kış önce Demirdağ uyandı.', saat: .755, ac: () => { me.p.set(0, 152, -650); evrenTickGenel(0); evrenSahne(-1.35); }, kare: (k, dt) => { const f = evren(); if (f) f.ai(f, dt); const e = smooth(0, 1, k); return { p: [lerp(26, 8, e), lerp(118, 146, e), lerp(-352, -412, e)], l: [0, lerp(166, 184, e), -655], f: lerp(40, 36, e), m: [0, 152, -650] }; } },
  { s: 5.4, y: 'Gökten taşlar yağdı, bozkıra yaratıklar indi.', saat: .28, ac: () => { s.tas = 0; }, kare: (k) => { const e = lerp(k, smooth(0, 1, k), .5), z = lerp(-120, 176, e), x = lerp(-46, 22, e), g = h(x, z), zl = z + 60, xl = lerp(-8, 26, e); if (!s.tas && k > .16) { s.tas = 1; tasDusur(O.TASL[0], 46, 205, 1); } return { p: [x, Math.max(g + 15, lerp(46, 21, e)), z], l: [xl, lerp(14, 11, e), zl], f: 56, m: [xl, 0, lerp(z + 24, zl, e)] }; } },
  { s: 5.8, y: 'Gökbörü Obası bir yiğit bekliyor.', saat: .305, ac: () => { me.p.set(5, h(5, 347), 347); me.ch.g.visible = true; me.yaw = Math.PI; }, kare: (k) => { const e = smooth(0, 1, k), y = h(5, 347); return { p: [lerp(-34, 5.4, e), lerp(y + 17, y + 2.7, smooth(.1, 1, k)), lerp(300, 352.3, e)], l: [lerp(2, 5, e), lerp(y + 1, y + 1.5, e), lerp(334, 340, e)], f: lerp(50, 57, e), m: [5, 0, 347] }; } }
];
export function sinemaAc(bitti) { s = { i: -1, t: 0, bitti, y: 0 }; O.sinema = 1; me.ch.g.visible = false; $('#sinema').hidden = false; $('#sinema p').textContent = ''; sonraki(); const gec = e => { e?.preventDefault?.(); if (s && s.top > .8) son(); }; s.gec = gec; $('#sinema').onpointerdown = gec; addEventListener('keydown', gec); s.top = 0; }
function sonraki() { s.i++; const S = SAHNE[s.i]; if (!S) return son(); s.t = 0; O.W.saat = S.saat; S.ac(); const y = $('#sinema p'); y.classList.remove('on'); void y.offsetWidth; y.textContent = S.y; y.classList.add('on'); s.ilk = 1; }
function son() { if (!s || s.son) return; s.son = 1; removeEventListener('keydown', s.gec); $('#sinema').onpointerdown = null; const b = s.bitti; O.perde(() => { s = null; O.sinema = 0; O.bak = null; me.ch.g.visible = true; $('#sinema').hidden = true; me.p.set(5, 0, 347); evrenTickGenel(0); b(); }); }
export function sinemaTick(dt, real) { if (!s) return; s.top += real; s.t += dt; const S = SAHNE[s.i]; if (!S) return; const k = clamp(s.t / S.s), q = S.kare(k, dt); O.bak = q; me.p.set(q.m[0], q.m[1] || h(q.m[0], q.m[2]), q.m[2]); if (s.ilk) { s.ilk = 0; O.W.hizli = 1; } const e = $('#sinema i.kr'), c = s.t < .5 ? 1 - s.t / .5 : s.t > S.s - .45 ? (s.t - S.s + .45) / .45 : 0; e.style.opacity = clamp(c).toFixed(2); if (s.t >= S.s && !s.son) { if (s.i === SAHNE.length - 1) son(); else sonraki(); } }
