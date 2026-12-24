// fare.js: klasik fare. Sol tık yürür, vurur, konuşur, toplar; sağ tuş kamerayı çevirir. Telefonda kısa dokunuş hedef seçer
import * as THREE from 'three';
import { V, G } from './core.js';
import { O } from './ortak.js';
import { me, mobs, canli, olc, yerde } from './savas.js';
import { uzak, menzil } from './soy.js';
import { alpler } from './alpler.js';
import { ring } from './efekt.js';
import { yolBul } from './yol.js';
import { acik } from './otoav.js';
let T = null, im = '', bt = 0, lp = V(), sk = 0, tk = 0; const a = V(), b = V(), d = V(), H = Math.hypot;
export const TUS = {
  klasik: { fwd: ['KeyW'], back: ['KeyS'], left: ['KeyA'], right: ['KeyD'], vur: ['Space', 'T:vur', 'G2', 'G7', 'OTO', 'TIK'], kac: ['KeyF', 'T:kac', 'G1'], kon: ['KeyE', 'T:kon', 'G0'], s0: ['Digit1', 'G3'] },
  nisan: { fwd: ['KeyW', 'ArrowUp'], back: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'], vur: ['M0', 'T:vur', 'G2', 'G7', 'OTO', 'TIK'], kac: ['Space', 'T:kac', 'G1'], kon: ['KeyE', 'KeyF', 'T:kon', 'G0'], s0: ['Digit1', 'M2', 'G3'] }
};
const svg = p => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='32' height='32' viewBox='0 0 32 32' stroke-linejoin='round' stroke-linecap='round'>${p}</svg>`)}")`;
const IM = {
  ok: svg("<path d='M4 3v21l5.500-4.800 3.600 8 4-1.800-3.600-7.800 7.500-.6z' fill='#ffd98a' stroke='#241204' stroke-width='2'/>") + ' 4 3, default',
  yar: svg("<path d='M3 3l5 1 15 15-4 4L4 8z' fill='#f4f7fa' stroke='#1a0d06' stroke-width='2'/><path d='M15 25l10-10M23 23l5 5' stroke='#1a0d06' stroke-width='6'/><path d='M15 25l10-10' stroke='#e0a63c' stroke-width='3'/><path d='M23 23l5 5' stroke='#a33a1c' stroke-width='3'/>") + ' 3 3, crosshair',
  npc: svg("<path d='M4 5h24v16H15l-7 7v-7H4z' fill='#fff3d6' stroke='#241204' stroke-width='2'/><path d='M10 11h12M10 15.500h8' stroke='#7a3a12' stroke-width='2.400'/>") + ' 6 6, pointer',
  esya: svg("<path d='M9 15V7.500a2.300 2.300 0 0 1 4.600 0V14 5a2.300 2.300 0 0 1 4.600 0v9-7.500a2.300 2.300 0 0 1 4.600 0V16v-4.500a2.200 2.200 0 0 1 4.200 0V20c0 5-3.500 9-9 9-4.500 0-7-2.500-9-6l-4.500-6.500c-1-2 1.500-3.800 3.200-2z' fill='#ffd98a' stroke='#241204' stroke-width='2'/>") + ' 12 6, grab',
  gecit: svg("<path d='M6 28V14a10 10 0 0 1 20 0v14z' fill='#8ad0ff' stroke='#0c1a2a' stroke-width='2'/><path d='M16 24V12M11 16l5-5 5 5' fill='none' stroke='#0c1a2a' stroke-width='3'/>") + ' 16 12, pointer', don: 'grabbing'
};
const imlec = t => { if (t !== im) { im = t; O.E.cv.style.cursor = IM[t] || ''; } };
// ekrandaki kutusu: x, üst, alt, yarı genişlik, uzaklık
function kutu(p, h, r, ek) { a.set(p.x, p.y, p.z).project(O.cam); if (a.z > 1) return null; b.set(p.x, p.y + h, p.z).project(O.cam); const G = O.E.w, Y = O.E.h, uz = O.cam.position.distanceTo(d.set(p.x, p.y + h / 2, p.z)), px = Y / (2 * Math.tan(O.cam.fov * Math.PI / 360)) / uz; return [(a.x * .5 + .5) * G, (-b.y * .5 + .5) * Y - 6 - ek, (-a.y * .5 + .5) * Y + 6 + ek, Math.max(r * px, 8) + 4 + ek, uz]; }
export function altinda(x, y, ek = 0) {
  let en = null, es = 1e9; const bak = (t, o, p, h, r, c = 0) => { const k = kutu(p, h, r, ek); if (!k || y < k[1] || y > k[2] || Math.abs(x - k[0]) > k[3]) return; const s = Math.abs(x - k[0]) / k[3] * 3 + k[4] * .12 + c; if (s < es) { es = s; en = { t, o }; } };
  for (const f of mobs) { if (!canli(f) || f.dusuyor || f.p.distanceTo(me.p) > 62) continue; if (f.hb?.length) for (const h of f.hb) bak('yar', f, d.clone().set(h.x, f.p.y, h.z), h.r * 2.2, h.r); else bak('yar', f, f.p, f.boyu || 1.6, (f.y.r || .4) * 1.15); }
  for (const n of O.npc || []) if (n.p.distanceTo(me.p) < 45) bak('npc', n, n.p, n.pz ? 1.7 : 1.95, n.pz ? 1.2 : .5, .5);
  for (const n of alpler) if (n.st !== 'ol' && !n.yok && !['duello', 'pusu', 'boys'].includes(n.is) && n.p.distanceTo(me.p) < 40) bak('alp', n, n.p, n.bin ? 2.9 : 1.9, n.bin ? .9 : .5, 1);
  for (const n of yerde) if (n.kon && !n.cek && n.p.distanceTo(me.p) < 40) bak('esya', n, n.p, .5, .4, 1.5);
  for (const g of O.gecit) if (g.g.visible && g.p.distanceTo(me.p) < 60) bak('gecit', g, g.p, g.nesne ? 1.5 : (g.yu || 2.2) * 1.9, g.nesne ? 1.1 : 2.1, 2);
  return en;
}
// imlecin gösterdiği yer
function yerBul(x, y) { const c = O.cam.position, Y = O.W.yer, h = t => Math.max(Y.yuru(c.x + d.x * t, c.z + d.z * t), -.9); d.set(x / O.E.w * 2 - 1, -(y / O.E.h) * 2 + 1, .5).unproject(O.cam).sub(c).normalize(); let t0 = 0; for (let t = .8; t < 140; t += Math.max(.5, t * .04)) { if (c.y + d.y * t < h(t)) { let t1 = t; for (let i = 0; i < 12; i++) { const m = (t0 + t1) / 2; c.y + d.y * m < h(m) ? t1 = m : t0 = m; } return V(c.x + d.x * t1, h(t1), c.z + d.z * t1); } t0 = t; } const l = H(d.x, d.z) || 1, q = V(me.p.x + d.x / l * 26, 0, me.p.z + d.z / l * 26); q.y = Y.yuru(q.x, q.z); return q; }
const tus = v => v ? O.inp.dn('TIK') : O.inp.up('TIK'); export function birak() { if (!T) return; T = null; tus(0); if (O.oto?.kl) O.oto = null; }
O.fareIs = () => !!T;
function git(x, z, r, dt, duz) {
  const o = O.oto; if (o?.kl && o.yp && H(o.h.x - x, o.h.z - z) < 6 && o.i < o.P.length - 2) { o.P[o.P.length - 1] = [x, z]; o.h = { x, z, r }; }
  else if (!o?.kl || H(o.h.x - x, o.h.z - z) > .5) { let P = [[me.p.x, me.p.z], [x, z]], yp = 0; if (!duz && H(x - me.p.x, z - me.p.z) > 2.5 && !acik(x, z)) { const q = yolBul(me.p.x, me.p.z, x, z); if (q.length > 1) { P = q; yp = 1; } } O.oto = { kl: 1, yp, P, i: yp ? 0 : 1, h: { x, z, r }, t: 0, lp: o?.lp || me.p.clone(), sk: o?.sk || 0, kc: o?.kc, ky: o?.ky }; }
  if (dt) { sk = H(me.p.x - lp.x, me.p.z - lp.z) < dt * 1.2 ? sk + dt : Math.max(0, sk - dt * 2); lp.copy(me.p); if (sk > .7) { sk = 0; if (++tk > 2) return birak(); const q = yolBul(me.p.x, me.p.z, x, z); if (q.length > 1) O.oto = { kl: 1, yp: 1, P: q, i: 1, h: { x, z, r }, t: 0, lp: me.p.clone(), sk: 0 }; } }
}
export function fareTick(dt) {
  const i = O.inp, kl = i.klasik && !i.touch, ok = O.mode === 'oyun' && !O.ui.pencereAcik() && me.st !== 'olu'; if (!ok) { birak(); O.ust = null; if (kl) imlec(O.mode === 'oyun' ? 'ok' : ''); return; } if (!kl && im) imlec('');
  const u = kl && !i.sur ? altinda(i.mx, i.my) : null; O.ust = u?.o || null; if (kl) imlec(i.sur ? 'don' : u ? u.t : 'ok');
  if (i.tik) { const t = i.tik, q = i.touch ? altinda(t.x, t.y, 12) : u; if (me.st === 'balik') O.oltaCek(); else if (q) { birak(); T = q; sk = tk = 0; if (q.t === 'yar') { me.hedef = q.o; O.S.play('tik', { vol: .35, rate: 1.3 }); } } else if (kl) { birak(); const p = yerBul(t.x, t.y); T = { t: 'yer' }; sk = tk = 0; git(p.x, p.z, .5); p.y += .12; ring(p, 1.1, .5, [2.6, 1.7, .5], .3); bt = 0; } }
  if (!T) return; if (i.move().l > .2 || i.d['T:vur'] || i.d.Space || i.d.M0 && !kl || (O.oto && !O.oto.kl)) return birak(); if (!dt) return;
  if (T.t === 'yer') { if (kl && i.bas) { if ((bt += dt) > .16) { bt = .06; const p = yerBul(i.mx, i.my); if (H(p.x - me.p.x, p.z - me.p.z) > 1) git(p.x, p.z, .5, 0, 1); } } else if (!O.oto) T = null; return; }
  const o = T.o; if (T.t === 'yar') { if (!canli(o) || o.yok) return birak(); me.hedef = o; if (o.hp !== T.hp) { T.hp = o.hp; T.ht = 0; } const q = olc(o), M = uzak() ? T.yk ? 4 : menzil() - (me.bin ? 5 : 2) : me.bin ? 2.5 : 2.2; if (q.l > M) { tus(0); git(q.x, q.z, M + (o.y.r || .4) - .3, dt); } else { if (O.oto?.kl) O.oto = null; tk = 0; tus(1); if ((T.ht = (T.ht || 0) + dt) > 2.4) { T.ht = 0; T.yk = 1; } } return; }
  const l = o.p.distanceTo(me.p), t = T.t; if (t === 'npc' || t === 'alp') { if (l > (o.pz ? 3.1 : 2.7)) return git(o.p.x, o.p.z, 2.3, dt); birak(); if (me.bin) O.attanIn(); me.yaw = Math.atan2(o.p.x - me.p.x, o.p.z - me.p.z); if (t === 'npc') O.konus(o.n); else { O.yakinA = o; O.konus(); } }
  else if (t === 'esya') { if (o.cek || o.x) return birak(); if (l > 1.7) return git(o.p.x, o.p.z, 1.1, dt); i.h.KeyZ = 1; birak(); }
  else if (t === 'gecit') { if (O.yakinG !== o) return git(o.p.x, o.p.z, 1.4, dt); birak(); if (me.bin) O.attanIn(); me.v.set(0, 0, 0); O.gecitGir(o); }
}
// seçilen yaratığın ayağında dönen halka; araziye oturur
let HL = null; const HN = 48; function halka() { const P = new Float32Array(HN * 6 + 6), U = new Float32Array(HN * 4 + 4), I = []; for (let i = 0; i <= HN; i++) { U.set([i / HN, 0, i / HN, 1], i * 4); if (i < HN) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setIndex(I); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -8, polygonOffsetUnits: -8, blending: THREE.AdditiveBlending, uniforms: { uTime: G.uTime, c: { value: new THREE.Color(1, .2, .1) } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; uniform float uTime; uniform vec3 c; void main(){ float a = u.x * 6.28318 * 3. + uTime * 2.2, s = smoothstep(-.35, .25, sin(a)), e = smoothstep(0., .25, u.y) * smoothstep(1., .55, u.y); gl_FragColor = vec4(c * e * (.35 + .9 * s), 1.); }' })); m.frustumCulled = false; m.renderOrder = 2; O.W.s.add(m); return m; }
export function halkaTick() { const f = O.mode === 'oyun' && me.st !== 'olu' ? me.hedef : null, u = !f || !canli(f) || f.ai ? null : f; if (!u) { if (HL) HL.visible = false; return; } HL = HL || halka(); HL.visible = true; const r = (u.y.r || .4) * 1.15 + .35, w = .13 + r * .05, P = HL.geometry.attributes.position, Y = O.W.yer, x = u.p.x, z = u.p.z; for (let i = 0; i <= HN; i++) { const q = i / HN * 6.28318, s = Math.sin(q), c = Math.cos(q); for (let k = 0; k < 2; k++) { const R = r + (k ? w : -w), a = x + s * R, b = z + c * R; P.setXYZ(i * 2 + k, a, Y.yuru(a, b) + .07, b); } } P.needsUpdate = true; HL.material.uniforms.c.value.setRGB(...(u.tas ? [.5, 1.5, 3] : u.y.boss ? [3.2, .9, .2] : [2.8, .32, .14])); }
