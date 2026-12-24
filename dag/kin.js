// kin.js: dövüşmezken kılıç kına girer, balta ve yay sırta asılır; tehlikede elle çekilir
import * as THREE from 'three';
import { V, clamp, lerp, smooth } from './core.js';
import { O } from './ortak.js';
import { KAT } from './insanmal.js';
import { esyaM } from './kisi.js';

let me = null; const A = new THREE.Matrix4(), B = new THREE.Matrix4(), C = new THREE.Matrix4(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), p0 = V(), p1 = V(), s0 = V(), h = V(), pm = V(), qm = new THREE.Quaternion(), BIR = V(1, 1, 1);
let tur = null, kn = null, yerel = new THREE.Matrix4(), ara = new THREE.Matrix4(), bos = 0, u = 0, yon = 0, LB = .8, ask = 'hips', SL = null;
const yerles = (p, d, x) => { const Y = d.clone().normalize(), X = x.clone().addScaledVector(Y, -x.dot(Y)).normalize(), Z = V().crossVectors(X, Y); return new THREE.Matrix4().makeBasis(X, Y, Z).setPosition(p); };

// kın: namlunun kendisinden, biraz şişirilmiş; ağzı ve ucu pirinç
function kinAg(geo) {
  const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position, n = g.attributes.normal, gn = new Float32Array(60); for (let i = 0; i < p.count; i++) { const k = Math.floor((p.getY(i) + .2) / .025); if (k >= 0 && k < 60) gn[k] = Math.max(gn[k], Math.abs(p.getZ(i))); } let bal = 0; for (let k = 6; k < 16; k++) if (gn[k] > gn[bal]) bal = k; const y0 = bal * .025 - .2 + .045, P = [], N = [], c = [], bC = [], bP = []; let mx = 0, any = 0; for (let i = 0; i < p.count; i++) mx = Math.max(mx, p.getY(i));
  // namlunun boyunca kesitler: ortası ve eni, üstüne oval deri kılıf
  const H = 14, za = new Float32Array(H + 1).fill(1e9), zb = new Float32Array(H + 1).fill(-1e9); let xm = 0, xn = 0; for (let i = 0; i < p.count; i += 3) for (let e = 0; e < 3; e++) { const a = i + e, b = i + (e + 1) % 3, ya = p.getY(a), yb = p.getY(b); if (Math.max(ya, yb) < y0) continue; any++; xm += p.getX(a); xn++; for (let k = 0; k <= H; k++) { const y = lerp(y0, mx - .02, k / H), t = Math.abs(yb - ya) < 1e-6 ? 0 : (y - ya) / (yb - ya); if (t < 0 || t > 1) continue; const z = lerp(p.getZ(a), p.getZ(b), t); za[k] = Math.min(za[k], z); zb[k] = Math.max(zb[k], z); } }
  if (any < 4) return null; xm /= Math.max(xn, 1); for (let k = 0; k <= H; k++) if (za[k] > zb[k]) { za[k] = k ? za[k - 1] : -.02; zb[k] = k ? zb[k - 1] : .02; }
  const R = [], SG = 12; for (const [t, ek] of [[0, .0045], [.05, .0045], [.052, 0], [.30, 0], [.302, .004], [.335, .004], [.337, 0], [.60, 0], [.895, 0], [.90, .0045], [.97, .0045], [1.0, .001], [1.012, -.012]]) { const f = Math.min(t, 1) * H, i = Math.min(H - 1, Math.floor(f)), u = f - i, c = (lerp(za[i], za[i + 1], u) + lerp(zb[i], zb[i + 1], u)) / 2, w = (lerp(zb[i], zb[i + 1], u) - lerp(za[i], za[i + 1], u)) / 2; R.push([lerp(y0, mx, t), c, Math.max(.004, Math.max(w, .013) + .0055 + ek), Math.max(.003, .0115 + ek), t < .051 || t > .899 || (t > .301 && t < .336)]); }
  const nok = (r, k) => { const [y, c, w, x, pr] = r, q = k / SG * 6.2832, sx = Math.cos(q), sz = Math.sin(q), l = Math.hypot(sx / x, sz / w) || 1; P.push(xm + sx * x, y, c + sz * w); N.push(sx / x / l * 127, 0, sz / w / l * 127, 0); c_.push(235, pr ? 120 : 0, 128, 255); const rg = pr ? [.52, .36, .14] : [.075, .040, .024]; bC.push(...rg.map(v => Math.sqrt(v) * 255), 0); bP.push(pr ? 80 : 150, pr ? 255 : 0, 0, ((pr ? KAT.celik : KAT.deri) + 1) * 12); }, c_ = c;
  for (let j = 0; j < R.length - 1; j++) for (let k = 0; k < SG; k++) { const A = R[j], B = [...R[j + 1]]; B[4] = A[4]; nok(A, k); nok(B, k); nok(B, k + 1); nok(A, k); nok(B, k + 1); nok(A, k + 1); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); for (const [k, a] of [['normal', new Int8Array(N)], ['color', new Uint8Array(c)], ['bC', new Uint8Array(bC)], ['bP', new Uint8Array(bP)]]) o.setAttribute(k, new THREE.BufferAttribute(a, 4, true)); o.userData.L = mx - y0; { const pp = geo.attributes.position, I = geo.index ? geo.index.array : Uint32Array.from({ length: pp.count }, (_, i) => i), ix = []; for (let i = 0; i < I.length; i += 3) if (Math.min(pp.getY(I[i]), pp.getY(I[i + 1]), pp.getY(I[i + 2])) < y0 + .012) ix.push(I[i], I[i + 1], I[i + 2]); const k = new THREE.BufferGeometry(); for (const a in geo.attributes) k.setAttribute(a, geo.attributes[a]); k.setIndex(new THREE.BufferAttribute(new Uint32Array(ix), 1)); o.userData.kabza = k; } return o;
}
const KG = {};
export function kinKur() { // giyinince: silaha göre askı yeri
  me = O.me; const ch = me.ch, soy = O.K.soy; if (kn) { kn.removeFromParent(); kn = null; } tur = soy === 'kam' || soy === 'okcu' ? null : me.bal ? 'sirt' : 'bel'; const kal = me.zirh >= 3 ? .035 : me.zirh >= 2 ? .02 : .005, sg = me.silah; SL = ch.b.handslotr;
  if (tur === 'bel') { ask = 'hips'; const M = yerles(V(.176 + kal, 1.005, .075), V(.13, -.60, -.79), V(1, 0, 0)); yerel.copy(ch.baglama('hips')).invert().multiply(M); ara.copy(ch.baglama('hips')).invert().multiply(yerles(V(-.06, 1.14, .40 + kal), V(.80, -.46, .28), V(-.194, 0, .981))); const g = sg.children[0].userData.tam || sg.children[0].geometry; KG[g.uuid] = KG[g.uuid] || kinAg(g); if (KG[g.uuid]) { kn = new THREE.Mesh(KG[g.uuid], esyaM()); LB = KG[g.uuid].userData.L; kn.castShadow = kn.receiveShadow = true; kn.matrixAutoUpdate = false; kn.matrix.copy(yerel); ch.b.hips.add(kn); } }
  else if (tur === 'sirt') { ask = 'chest'; const M = yerles(V(.02, 1.13, -.205 - kal), V(-.50, .86, -.02), V(0, 0, 1)); yerel.copy(ch.baglama('chest')).invert().multiply(M); LB = .5; }
  me.kin = 0; u = 0; yon = 0; bos = 0;
}
function tak(k) { const s = me.silah; if (!s) return; if (tur === 'bel') { if (s.children[1]) s.children[1].visible = !k; const m = s.children[0], K = KG[(m.userData.tam || m.geometry).uuid]; if (K) { m.userData.tam = m.userData.tam || m.geometry; m.geometry = k ? K.userData.kabza : m.userData.tam; } } if (k) { s.matrixAutoUpdate = false; s.matrix.copy(yerel); me.ch.b[ask].add(s); } else { s.matrixAutoUpdate = true; s.position.set(0, 0, 0); s.quaternion.identity(); SL.add(s); } me.kin = k; }
export function kinCek() { if (!me || !tur || (!me.kin && !yon)) return; const g = me.kin || yon; yon = me.kyon = 0; u = 0; tak(0); bos = 0; if (g && tur === 'bel') O.S.play('kilicc', { vol: .55, jitter: .05 }); else if (g) O.S.play('a_kayis', { vol: .8 }); }
O.kinCek = kinCek;
// her kare: sav, okla, bin... silah gerekiyorsa hemen elde; ortalık sakinse yerine
export function kinTick(dt) {
  if (!me || !tur || !me.silah || me.el !== 'el') return; const st = me.st, dov = !(st === 'serbest' || st === 'kac' || st === 'olu') || me.bv || O.boys || me.dov > 5.6; if (dov) { if (me.kin || yon) kinCek(); bos = 0; return; } if (O.mode !== 'oyun' && O.mode !== 'baslik') return;
  let yak = me.dov > 0 ? 1 : 0; if (!yak && (me.kin || bos > 0)) for (const f of O.mobs) if (f.kiz && f.st !== 'ol' && !f.yok && f.p.distanceToSquared(me.p) < 130) { yak = 1; break; }
  if (yak) { bos = 0; if (me.kin && !yon) { yon = -1; u = 1; } else if (yon > 0) yon = -1; } else { bos += dt; if (!me.kin && !yon && bos > (O.bolge === 'koy' ? .8 : 2.2) && st === 'serbest') { yon = 1; u = 0; } } if (yon) { u = clamp(u + yon * dt / (yon > 0 ? .95 : .55)); if (yon > 0 && u >= 1) { yon = 0; tak(1); } else if (yon < 0 && u <= 0) { yon = 0; tak(0); } else if (me.kin) me.kin = 0; } me.kyon = yon;
}
// ch.update sonrası: silahı elden askıya taşı, eli kabzaya uzat
export function kinPoz() {
  if (!yon || !me?.silah) return; const ch = me.ch, s = me.silah, bel = tur === 'bel'; if (s.parent !== O.W.s) { s.matrixAutoUpdate = false; O.W.s.add(s); if (yon > 0) O.S.play(bel ? 'kilicg' : 'a_kayis', { vol: bel ? .5 : .8, delay: bel ? .30 : .2 }); else O.S.play(bel ? 'kilicc' : 'a_kayis', { vol: .5 }); }
  const a = smooth(0, .24, u), e2 = smooth(.20, .50, u), k = bel ? smooth(.46, .84, u) : smooth(.35, .75, u), w = smooth(0, bel ? .22 : .34, u) * smooth(1, .84, u); // kabza yolu: el -> karın önü (uç sola iner) -> kın ağzı -> içeri
  B.multiplyMatrices(ch.b[ask].matrixWorld, yerel); if (bel) B.multiply(C.makeTranslation(0, -Math.min(LB * 1.02, .70) * (1 - k), 0)); else B.multiply(C.makeTranslation(0, .12 * (1 - k), .16 * (1 - k))); B.decompose(p1, q1, s0); if (bel && e2 < 1) { B.multiplyMatrices(ch.b.hips.matrixWorld, ara).decompose(pm, qm, s0); p1.lerpVectors(pm, p1, e2); q1.slerpQuaternions(qm, q1, e2); }
  const ku = 'r'; if (w > .01) { h.copy(p1); if (!bel) { ch.bone('neck', h); const y = ch.yaw, sx = ku === 'l' ? .16 : -.16; h.x += Math.cos(y) * sx; h.z -= Math.sin(y) * sx; h.y += .10 * (1 - k); } ch.reach('upperarm' + ku, 'lowerarm' + ku, 'hand' + ku, h, w * .96); }
  A.copy(SL.matrixWorld); A.decompose(p0, q0, s0); const e = bel ? a : k; p0.lerp(p1, e); q0.slerp(q1, e); s.matrix.compose(p0, q0, BIR); s.matrixWorld.copy(s.matrix); for (const c of s.children) c.updateMatrixWorld(true);
}
