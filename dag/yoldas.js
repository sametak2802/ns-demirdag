// yoldas.js: Gökbörü. Yanında koşar, yerdekini toplar, vurduğunu ısırır
import { V, clamp, damp, angDiff, rnd } from './core.js';
import { Char4 } from './dort.js';
import { O } from './ortak.js';
import { yerde, mobs, vur, yuruMe } from './savas.js';
const tmp = V(), v = V(), yer = (x, z) => O.W.yer.yuru(x, z); let k = null; const y = { p: V(), yaw: 0, hz: 0, st: 'takip', t: 0, cd: 0, ad: 'Gökbörü', yan: 1 };
export const yoldas = y; O.yoldasKur = () => { if (!O.K?.kurt) { if (k) k.g.visible = false; y.var = 0; return; } if (!k) { k = new Char4(O.K4.kurt, 1.02, O.MK.kurt('gok')); O.W.s.add(k.g); } k.g.visible = true; y.var = 1; const m = O.me; y.p.set(m.p.x + 1.6, 0, m.p.z + 1.2); y.p.y = yer(y.p.x, y.p.z); y.yaw = m.yaw; };
export function yoldasTick(dt) {
  if (!y.var || !k) return; const m = O.me; y.t += dt; y.cd -= dt; const d = y.p.distanceTo(m.p); if (d > 45) { const a = m.yaw + 2.6; y.p.set(m.p.x + Math.sin(a) * 3, 0, m.p.z + Math.cos(a) * 3); y.p.y = yer(y.p.x, y.p.z); }
  let hx = m.p.x, hz = m.p.z, dur = 2.4, hiz = 0; const es = O.mode === 'oyun' && m.st !== 'olu' ? yerde.filter(o => o.kon && !o.cek && o.t > .8 && o.p.distanceTo(m.p) < 13 && !(o.git > O.E.time)).sort((a, b) => a.p.distanceToSquared(y.p) - b.p.distanceToSquared(y.p))[0] : null, h = m.hedef && !m.hedef.tas && m.hedef.st !== 'ol' && m.dov > 0 && m.hedef.p.distanceTo(m.p) < 9 ? m.hedef : null;
  if (h) { hx = h.p.x; hz = h.p.z; dur = h.y.r + 1.0; } else if (es) { hx = es.p.x; hz = es.p.z; dur = .55; } else { const a = m.yaw + 2.5 * y.yan; hx += Math.sin(a) * 2; hz += Math.cos(a) * 2; dur = .7; if (y.t > 9) { y.t = 0; if (Math.random() < .5) y.yan *= -1; } }
  tmp.set(hx - y.p.x, 0, hz - y.p.z); const l = tmp.length(); if (l > dur + (y.hz > .3 ? 0 : .7)) hiz = clamp(l * 2.4, 2, m.bin ? 16 : 10.5); else if (h && y.cd < 0) { y.cd = rnd(1.0, 1.5); k.saldir('isir', .62); O.sc.wait(.28).then(() => { if (h.st !== 'ol' && !h.yok && h.p.distanceTo(y.p) < h.y.r + 2) vur(h, .34, tmp.copy(h.p).sub(y.p).setY(0).normalize().clone(), 0, { yol: 1 }); }); } else if (es && l < dur + .8) { if (!O.yoldasAl?.(es)) es.git = O.E.time + 6; }
  if (l > .3 && (hiz || h)) y.yaw += clamp(angDiff(y.yaw, Math.atan2(tmp.x, tmp.z)), -9 * dt, 9 * dt); y.hz = damp(y.hz, hiz, 7, dt); if (y.hz > .05) { v.set(Math.sin(y.yaw), 0, Math.cos(y.yaw)).multiplyScalar(y.hz); yuruMe(y.p, v, dt, .35); } y.p.y = damp(y.p.y, yer(y.p.x, y.p.z), 16, dt || .016); k.g.position.copy(y.p); k.yaw = y.yaw; k.look = clamp(angDiff(y.yaw, Math.atan2(m.p.x - y.p.x, m.p.z - y.p.z)), -1, 1) * (y.hz < .5 && !h ? 1 : 0); k.update(dt, y.hz, yer);
}
