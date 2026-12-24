// ses.js: gerçek kayıtlardan adım, nal ve doğa sesleri; yerin cinsi, mağara yankısı, ayak izi, soğukta soluk
import * as THREE from 'three';
import { V, rnd, clamp, damp, smooth, pick } from './core.js';
import { O } from './ortak.js';

const t = V(), u = V();
// ses paketlerindeki kayıtların oyun içi düzeyi (eski seslerle aynı yükseklik)
const KZ = { savur: 1.7, agirsavur: 1.6, et: 1.6, vurus: 1.5, zirhvur: 1.5, kilicc: 1.5, kilicg: 1.5, yay: 1.6, okuc: 1.6, oksap: 1.6, caba: 1.5, aci: 1.9, olumses: 1.9, kisneme: 2.3, horul: 1.8, kurt: 2.4, homur: 2.6, ulumaU: 2.4, domuz: 2.4, ayi: 2.9, kukre: 2.3, ors: 1.7, akce: 1.7, topla: 1.6, kumas: 1.4, giy: 1.8, icis: 2, dusme: 1.8, tas: 1.9, yer: 2.4, darbe: 1.7, dalk: 1.5, suatla: 1.7, gokgur: 2 };
const LUP = ['kus', 'kusorman', 'gece', 'ruzgar', 'ruzgarkar', 'ruzgarcol', 'ates', 'sukiyi', 'yagmur', 'damla', 'kaynar', 'kalabalik', 'nefes'];

let J = null; const ham = {};
export async function sesIndir() { // paketler oyun açıldıktan sonra arkadan iner
  try { J = await (await fetch('assets/sesler.json')).json(); } catch { return; } const S = O.S; S.ham = {}; S.dg = J.d; const al = async k => { const r = await fetch(`assets/${k}.mp3`); if (!r.ok) throw 0; return r.arrayBuffer(); };
  for (const k of ['adim', 'sesler']) try { ham[k] = await al(k); sesKur(); } catch { /* bu paket inmedi */ } for (const k of LUP) try { S.ham[k] = { b: await al(k) }; } catch { /* bu ses inmedi */ }
}
export async function sesKur() { const S = O.S; if (!S.c || !J) return; for (const k of ['adim', 'sesler']) { const h = ham[k]; if (!h) continue; ham[k] = null; try { S.paket(await S.c.decodeAudioData(h.slice(0)), J.p[k], k === 'adim' ? 'a_' : '', k === 'adim' ? {} : KZ); } catch { /* açılamadı */ } } }

/* ---------- Yerin cinsi ---------- */
export function yuzey(x, y, z) {
  const Y = O.W.yer; if (O.zindan) return 'tas'; const h = Y.h(x, z); if (y - h > .16 && h > -.05) return Math.hypot(x, z - 330) < 70 ? 'ahsap' : 'tas'; if (h < -.04 && !Y.buz(x, z)) return y - h > .3 ? 'ahsap' : 'su';
  const b = Y.biom(x, z), i = b.indexOf(Math.max(...b)), yol = Y.yol(x, z), is = O.W.islak || 0; if (Y.egim(x, z) > .78) return 'tas'; if (i === 3) return yol > .6 ? 'cakil' : 'kar'; if (i === 2) return 'kum'; if (i === 4) return 'cakil'; if (yol > .45) return is > .55 ? 'camur' : 'toprak'; if (is > .75 && i === 0 && yol > .2) return 'camur'; return i === 1 ? 'yaprak' : 'ot';
}
// adım: yürürken topuktan burna yumuşak basış, koşarken kısa ve tok. ben: kahramanın kendisi
const AY = { ot: .50, yaprak: .42, toprak: .50, cakil: .46, kum: .50, kar: .62, tas: .60, ahsap: .62, su: .62, camur: .50 };
O.adimAt = (p, v, ben = 1, k = 0) => {
  const S = O.S, y = yuzey(p.x, p.y, p.z), kos = v > 3.4, n = 'a_' + y + (kos && S.b['a_' + y + '_k'] ? '_k' : ''), g = AY[y] * (.62 + .42 * smooth(1, 6, v)), r = (kos ? 1.04 : .97) * (ben ? 1 : .94);
  if (!ben) { S.at(n, p, O.cam, { vol: g * .9, ref: 2.6, rate: r, jitter: .08 }); return y; }
  S.play(n, { vol: g * rnd(.82, 1.05), rate: r, jitter: .05, pan: k ? .10 : -.10 }); if (O.W.islak > .5 && y !== 'su' && y !== 'camur' && Math.random() < .5) S.play('a_camur', { vol: .12 * O.W.islak, jitter: .1 });
  const z = O.me?.zirh || 0; if (z >= 3) S.play('a_zincir', { vol: (kos ? .42 : .24) * rnd(.7, 1.1), rate: z === 5 ? .88 : 1, jitter: .06, delay: .03 }); else if (z >= 1 && (kos || Math.random() < .5)) S.play('a_kayis', { vol: (kos ? .30 : .18) * rnd(.6, 1), jitter: .1, delay: .04 }); return y;
};
// nal: her ayağın yere bastığı anda
O.nalAt = (p, v, ben = 1) => { const S = O.S, y = yuzey(p.x, p.y, p.z), sert = y === 'tas' || y === 'ahsap' || y === 'cakil', yum = y === 'kar' || y === 'kum' || y === 'su', g = (.34 + .42 * smooth(1, 12, v)) * (yum ? .7 : 1), o = { rate: 1, jitter: .09, ref: 7 }; if (ben) S.play(sert ? 'a_nal_tas' : 'a_nal', { ...o, vol: g * rnd(.75, 1.1), pan: rnd(-.12, .12) }); else S.at(sert ? 'a_nal_tas' : 'a_nal', p, O.cam, { ...o, vol: g }); if (yum) (ben ? S.play('a_' + y + (y === 'su' ? '' : '_k'), { vol: g * .7, rate: .86, jitter: .1 }) : 0); return y; };

/* ---------- Ayak izi: karda, kumda, çamurda bir süre kalır ---------- */
const NI = 140; let iz = null, izi = 0;
function izKur() {
  const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(1, 1, 3, 5).rotateX(-Math.PI / 2); g.index = p.index; g.setAttribute('position', p.attributes.position); g.setAttribute('uv', p.attributes.uv); const a = new THREE.InstancedBufferAttribute(new Float32Array(NI * 4), 4), b = new THREE.InstancedBufferAttribute(new Float32Array(NI * 4).fill(-99), 4), e = new THREE.InstancedBufferAttribute(new Float32Array(NI * 2), 2); for (const q of [a, b, e]) q.setUsage(THREE.DynamicDrawUsage); g.setAttribute('a', a); g.setAttribute('b', b); g.setAttribute('e', e);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { uT: { value: 0 }, sd: { value: V(0, 1, 0) } }, vertexShader: `attribute vec4 a, b; attribute vec2 e; uniform float uT; varying vec2 u; varying vec3 k; varying float t; varying vec2 sn; void main(){ float c = cos(a.w), s = sin(a.w), at = b.z > .5 ? 1. : 0.; vec2 q = position.xz * (at > .5 ? vec2(.15, .16) : vec2(.125, .30)); vec3 p = vec3(a.x + q.x * c + q.y * s, a.y, a.z - q.x * s + q.y * c); p.y += .012 + (p.x - a.x) * e.x + (p.z - a.z) * e.y; u = uv * 2. - 1.; u.x *= b.w; k = vec3(b.y, at, 0.); t = clamp(1. - (uT - b.x) / (b.y > .8 ? 55. : 30.), 0., 1.) * step(uT, b.x + 60.); sn = vec2(c, s); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
    fragmentShader: `uniform vec3 sd; varying vec2 u, sn; varying vec3 k; varying float t; float el(vec2 p, vec2 c, vec2 r){ return length((p - c) / r); } void main(){ if(t < .01) discard; float d; if(k.y > .5){ float o = length(u / vec2(.92, .95)), i = length((u - vec2(0., -.25)) / vec2(.50, .72)); d = max(o - 1., (1. - i) * .8); d = d * 1.2 + 1.; } else { float bb = el(u, vec2(.10, .36), vec2(.78, .52)), tk = el(u, vec2(-.02, -.62), vec2(.56, .34)), bl = el(u, vec2(.02, -.14), vec2(.46, .40)); d = min(min(bb, tk), bl); } float ic = smoothstep(1.02, .80, d), ke = smoothstep(1.30, 1.02, d) * (1. - ic); vec2 sl = vec2(sd.x * sn.x - sd.z * sn.y, sd.x * sn.y + sd.z * sn.x); float ya = dot(normalize(u + 1e-4), normalize(sl + 1e-4)); float a = ic * (.34 + .16 * ya) - ke * (.10 + .30 * max(-ya, 0.)) * .0 + ke * .10 * max(ya, 0.); a *= smoothstep(0., .35, t) * k.x; gl_FragColor = vec4(vec3(.02, .025, .04), clamp(a, 0., .62)); }` });
  iz = new THREE.Mesh(g, m); iz.frustumCulled = false; iz.renderOrder = 1; g.instanceCount = NI; O.W.s.add(iz); iz.e = { a, b, e };
}
O.iz = (p, yaw, k, at = 0, y = null) => { const Y = O.W.yer; if (O.zindan) return; y = y || yuzey(p.x, p.y, p.z); const g = y === 'kar' ? 1 : y === 'kum' ? .85 : y === 'camur' ? .9 : y === 'toprak' && O.W.islak > .2 ? .6 : 0; if (!g) return; if (!iz) izKur(); const i = izi++ % NI, h = Y.yuru(p.x, p.z), dx = (Y.yuru(p.x + .2, p.z) - Y.yuru(p.x - .2, p.z)) / .4, dz = (Y.yuru(p.x, p.z + .2) - Y.yuru(p.x, p.z - .2)) / .4, { a, b, e } = iz.e; a.setXYZW(i, p.x, h, p.z, yaw + (at ? 0 : k ? -.12 : .12)); b.setXYZW(i, O.E.time, g, at, k ? -1 : 1); e.setXY(i, dx, dz); for (const q of [a, b, e]) { q.clearUpdateRanges(); q.addUpdateRange(i * q.itemSize, q.itemSize); q.needsUpdate = true; } };

/* ---------- Ortam: kuşlar, rüzgâr, su, ateş, oba uğultusu; hepsi yere ve saate göre ---------- */
let su = 99, sut = 0, rz = .4, rzh = .4, tek = 8, dsu = null; O.ruzgar = V(.6, 0, .3);
function suUzak(p) { const Y = O.W.yer; let m = 99; dsu = null; if (O.zindan) return m; for (const d of [2, 6, 12, 20]) for (let i = 0; i < 8; i++) { const a = i * .785 + d, x = p.x + Math.cos(a) * d, z = p.z + Math.sin(a) * d; if (Y.h(x, z) < -.12 && !Y.buz(x, z)) { dsu = [x, z]; return d; } } return m; }
export function ortam(dt, o) {
  const S = O.S, W = O.W, b = W.b, g = W.gece, p = o.p, ic = O.zindan ? 1 : 0, dis = 1 - ic, yk = b[0] + b[1], y = W.yag || 0, gun = 1 - g; if (iz) { iz.material.uniforms.uT.value = O.E.time; iz.material.uniforms.sd.value.copy(W.sd); }
  if ((rzh -= dt) < -6) rzh = rnd(0, 8); const hf = .32 + .30 * Math.sin(O.E.time * .11) + .22 * Math.sin(O.E.time * .043 + 1) + b[3] * .25 + b[4] * .1 + y * .4 + (W.firt || 0) * .8; rz = damp(rz, clamp(hf, .05, 1.5), .8, dt); const a = .5 + Math.sin(O.E.time * .02) * .6; O.ruzgar.set(Math.cos(a) * rz * 2.2 * dis, 0, Math.sin(a) * rz * 2.2 * dis); W.rz = rz * dis;
  if ((sut -= dt) < 0) { sut = .5; su = suUzak(p); } const yuk = smooth(40, 130, p.y);
  S.loop('kus', dis * b[0] * gun * (1 - y) * .75); S.loop('kusorman', dis * b[1] * gun * (1 - y * .8) * .8); S.loop('gece', dis * (yk + b[2] * .4) * g * (1 - y * .8) * .75);
  S.loop('ruzgar', dis * yk * (.10 + .42 * rz * rz + .3 * yuk)); S.loop('ruzgarkar', dis * (b[3] * (.22 + .5 * rz) + b[4] * .20 + yuk * .3)); S.loop('ruzgarcol', dis * b[2] * (.14 + .52 * rz)); S.loop('ates', (O.zindan ? .10 : .85 / (1 + o.ates * .34)) * (o.ates < 40 || ic ? 1 : 0)); S.loop('sukiyi', dis * (su < 90 ? .55 / (1 + su * .16) : 0)); S.loop('yagmur', y * (ic ? .06 : .62)); S.loop('damla', O.zindan?.mag ? .60 : 0); S.loop('kaynar', dis * b[4] * (.10 + .4 * smooth(80, 45, Math.hypot(p.x, p.z + 655)))); const kd = Math.hypot(p.x, p.z - 330); S.loop('kalabalik', dis * (.10 + .42 * gun) * smooth(70, 12, kd) * .8);
  const yr = O.me; if (yr) { const v = Math.hypot(yr.v.x, yr.v.z), z = O.mode === 'oyun' && !yr.bin && yr.st !== 'olu' ? (v > 5.2 ? .055 : v > 2.5 ? .01 : -.09) + (yr.dov ? .03 : 0) : -.2; yr.yor = clamp((yr.yor || 0) + z * dt); S.loop('nefes', O.mode === 'oyun' ? smooth(.45, 1, yr.yor) * .34 : 0, .92 + yr.yor * .16); }
  S.yanki(ic ? O.zindan.mag ? 2.1 : 2.8 : 0, ic ? O.zindan.mag ? .34 : .28 : 0, O.zindan?.mag ? 2600 : 3600);
  if ((tek -= dt) < 0 && !ic && O.mode !== 'yukle') { tek = rnd(9, 26); const L = []; if (kd < 75) { if (gun > .5) L.push('koyun', 'koyun', 'kopek', 'horul'); else L.push('kopek'); if (W.saat > .22 && W.saat < .33) L.push('horoz', 'horoz', 'horoz'); } if (y < .3) { if (b[1] > .4) L.push(g > .5 ? 'baykus' : 'karga', g > .5 ? 'baykus' : 'dalk'); if (b[0] > .5 && kd > 90) L.push(g > .5 ? 'baykus' : 'karga'); if (b[3] + b[4] > .5) L.push('karga'); } if (su < 13 && y < .5) L.push('suatla'); if (L.length) { const n = pick(L), q = rnd(6.28), d = rnd(24, 60); if (n === 'suatla' && dsu) t.set(dsu[0], 0, dsu[1]); else t.set(p.x + Math.cos(q) * d, p.y + rnd(1, 8), p.z + Math.sin(q) * d); S.at(n, t, O.cam, { vol: n === 'suatla' ? .5 : .85, ref: 16, rate: rnd(.94, 1.06) }); } }
  soguk(dt, b[3] * dis);
}
// soğukta ağızdan çıkan buhar: kahraman, atı ve yakındakiler
let sg = 0; function soguk(dt, k) { if (k < .45 || !O.P) return; sg += dt; if (sg < .12) return; sg = 0; const ver = (h, f, s = 1) => { const n = h.nef || 0, q = Math.sin(n); if (q > -.15 || q < -.95) return; h.bone('head', t); const y = h.yaw, dx = Math.sin(y), dz = Math.cos(y); O.P.emit(u.set(t.x + dx * .16 * s, t.y + .04 * s, t.z + dz * .16 * s), V(dx * rnd(.5, .9) + rnd(-.1, .1), rnd(.05, .25), dz * rnd(.5, .9) + rnd(-.1, .1)), { type: 2, life: rnd(.9, 1.5), s0: .05 * s, s1: .30 * s, drag: 2.2, c0: [.80, .84, .90], a: .20 * k * f, op: .5 }); }; const m = O.me; if (m?.ch && m.st !== 'olu') ver(m.ch, 1); for (const o of O.npc || []) if (o.ch.g.visible && o.p.distanceToSquared(m.p) < 160) ver(o.ch, .8); }
