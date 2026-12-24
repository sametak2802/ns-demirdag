// kisi.js: insanları kuran atölye. Beden + kıyafet + yüz + saç + eldeki eşya; kahraman, köylü, haydut, oyuncu
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { V } from './core.js';
import { O } from './ortak.js';
import { HR, hareketAc, insanHazir, Tur, Insan } from './insan.js';
import { DOK, dokuDizi, kumasM, tenM, kilM, paketAc, birles, tekParca, KAT } from './insanmal.js';
import { RENK } from './malzeme.js';
const YUZLER = ['alp', 'okcu', 'kam', 'lanetli', 'n1', 'n2', 'n3', 'n4', 'k1', 'k2', 'k3'], B = {}, Y = {}, KC = {}; let N = null;
export const YUKLE = YUZLER;
export async function kisiYukle(A, noise) {
  N = noise; await hareketAc(A.j.hareket); delete A.j.hareket; insanHazir(); DOK.c = dokuDizi(A.t.kumas_c.image); DOK.n = dokuDizi(A.t.kumas_n.image); for (const k of ['kumas_c', 'kumas_n']) delete A.t[k];
  for (const b of ['e', 'k']) { const j = A.j['insan_' + b]; B[b] = { S: await paketAc(j), MAL: j.MAL, tur: new Tur(j.tur), JEek: j.JEek || {} }; delete A.j['insan_' + b]; }
  for (const y of YUZLER) { const j = A.j['yuz_' + y], t = A.t['yuz_' + y], k = A.t['kil_' + y]; for (const x of [t, k]) if (x) { x.flipY = true; x.wrapS = x.wrapT = THREE.ClampToEdgeWrapping; x.needsUpdate = true; } Y[y] = { P: await paketAc(j), je: j.je, t, k }; delete A.j['yuz_' + y]; }
}
/* ---------- Eldeki eşya: eski ağ, yeni malzeme ---------- */
const EM = { bicak: ['celik', .22], celik: ['celik', .30], demir: ['dovme', .46], koyu: ['deri', .8], ahsap: ['ahsap', .62], deri: ['deri', .62], deri2: ['deri2', .66], altin: ['celik', .26], pirinc: ['celik', .32], gumus: ['celik', .26], bakir: ['celik', .36], ip: ['kaba', .95], tas: ['tas', .9], boynuz: ['ahsap', .42], kemik: ['tas', .55], korcelik: ['dovme', .42], ayazcelik: ['celik', .28], kumas1: ['kece', .92], kumas2: ['kece', .92], kumas3: ['keten', .94], kumas: ['kaba', .95], bordo: ['kece', .86], tug: ['kurk', .85], kurk: ['kurk', .95], zincir: ['zincir', .46] };
const kok = c => Math.round(Math.sqrt(c) * 255);
export function esyaGeo(P, ov = {}) { // [[malzeme, ağ], ...] -> kumasM ile çizilen tek ağ
  return mergeGeometries(P.map(([k, g]) => { const [c, r, m, e] = ov[k] || RENK[k] || RENK.deri, q = EM[k], n = g.attributes.position.count, o = new THREE.BufferGeometry(), C = new THREE.Color(c), a = new Uint8Array(n * 4), b = new Uint8Array(n * 4), pn = g.attributes.normal, nn = new Int8Array(n * 4), cl = new Uint8Array(n * 4), gc = g.attributes.color; for (let i = 0; i < n; i++) { a.set([kok(C.r), kok(C.g), kok(C.b), Math.min(255, e * 16)], i * 4); b.set([(q ? q[1] : r) * 255, m * 255, 0, q ? (KAT[q[0]] + 1) * 12 : 0], i * 4); nn[i * 4] = pn.getX(i) * 127; nn[i * 4 + 1] = pn.getY(i) * 127; nn[i * 4 + 2] = pn.getZ(i) * 127; cl.set(gc ? [gc.getX(i) * 255, gc.getY(i) * 255, 128, 255] : [235, 0, 128, 255], i * 4); }
    o.setAttribute('position', new THREE.BufferAttribute(Float32Array.from({ length: n * 3 }, (_, i) => g.attributes.position.getComponent(i / 3 | 0, i % 3)), 3)); o.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); o.setAttribute('color', new THREE.BufferAttribute(cl, 4, true)); o.setAttribute('bC', new THREE.BufferAttribute(a, 4, true)); o.setAttribute('bP', new THREE.BufferAttribute(b, 4, true)); const ix = g.index ? g.index.array : Uint32Array.from({ length: n }, (_, i) => i); o.setIndex(new THREE.BufferAttribute(new Uint32Array(ix), 1)); return o; }));
}
let SM_ = null; export const esyaM = () => SM_ = SM_ || Object.assign(kumasM(N, { temiz: 1 }), { side: THREE.FrontSide }); const EG = {}; export const esyaAg = (ad, ov) => EG[ad] = EG[ad] || esyaGeo(O.SX[ad] || O.SX.kilic1, ov);
/* ---------- Kıyafet listesi ---------- */
const TAK = { 1: ['ust', 'alt'], 2: ['ust', 'alt', 'z2', 'b1'], 3: ['ust', 'alt', 'z3', 'b3'], 4: ['ust4', 'alt', 'z4', 'b4'], 5: ['ust', 'alt', 'z5', 'b5'] };
export function kisi(o) { // { beden, parca, yuz, ov, sac, sacsiz, el, ten }
  const key = JSON.stringify([o.beden || 'e', o.parca, o.yuz, o.ov, o.sac, o.sacsiz, o.el?.map(e => e.slice(0, 2)), o.ten]); if (KC[key]) return KC[key]; const b = B[o.beden || 'e'], y = Y[o.yuz], P = o.parca.map(k => b.S[k]).filter(Boolean), g = birles(P, b.MAL, o.ov || {}), je = {}; for (const k of o.parca) Object.assign(je, b.JEek[k] || {});
  y.gt = y.gt || tekParca(y.P.ten); const kk = 'k' + (o.sacsiz ? 0 : 1) + (o.sac || ''); y[kk] = y[kk] || tekParca([y.P.kil, o.sacsiz ? null : y.P.sac], 1, o.sac); const parca = [{ geo: g, mat: v => kumasM(N, { vur: v, isi: o.isi }), ad: 'kiyafet' }, { geo: y.gt, mat: v => tenM(y.t, { vur: v, kaba: !!o.kaba, sol: o.sol }), ad: 'ten' }]; if (y.k) parca.push({ geo: y[kk], mat: v => kilM(y.k, { vur: v }), ad: 'kil', yakin: 1 });
  return KC[key] = { insan: 1, tur: b.tur, je: { ...y.je, ...je }, parca, el: o.el || [] };
}
/* ---------- Eski renk tablosu -> yeni parça renkleri ---------- */
const hx = c => '#' + (c >>> 0).toString(16).padStart(6, '0'), koyu = (c, k) => { const q = new THREE.Color(c); return '#' + q.multiplyScalar(k).getHexString(); };
export function renkCevir(r = {}) { const o = {}, a = r.kumas1?.[0], b = r.kumas2?.[0], d = r.deri?.[0], k = r.kurk?.[0]; if (a !== undefined) for (const m of ['yun', 'mintan', 'cuppe', 'elbise']) o[m] = hx(a); if (b !== undefined) { for (const m of ['serit', 'mintan_serit', 'cuppe_serit', 'elbise_serit', 'kusak', 'koylu_kusak', 'kadin_kusak', 'cepken']) o[m] = hx(b); } if (d !== undefined) { o.deri = hx(d); o.deri_koyu = koyu(d, .5); o.kemer = koyu(d, .42); o.cizme = koyu(d, .55); } if (k !== undefined) o.kurk = hx(k); return { ...o, ...(r.ek || {}) }; }
/* ---------- Kahraman ---------- */
const SOYR = { alp: { yun: '#7a2a1e', serit: '#c39848' }, okcu: { yun: '#38492c', serit: '#a07a42', salvar: '#4b4030', deri: '#5a3a22', deri_koyu: '#38251a' }, kam: { cuppe: '#2b3d58', cuppe_serit: '#a07a3c', kusak: '#7a2a1e', kurk: '#8d867c', yun: '#2b3d58', serit: '#a07a3c' }, lanetli: { yun: '#241f24', serit: '#5e1812', salvar: '#1c191c', deri: '#33231d', deri_koyu: '#1c1412', cizme: '#1f1814', kemer: '#1c1412', toka: '#6e6a68', pul: '#6c6a70' } };
export function kahramanKind(soy, z, k, boya = {}) {
  const P = soy === 'kam' && z < 3 ? ['cuppe', ...(z === 2 ? ['kurkomuz', 'b1'] : [])] : TAK[z || 1].slice(); if (soy === 'kam') P.push('muska'); if (k) P.push('m' + k); const ov = { ...SOYR[soy] }, q = renkCevir({ kumas1: boya.kumas1 !== undefined ? [boya.kumas1] : undefined, kumas2: boya.kumas2 !== undefined ? [boya.kumas2] : undefined, deri: boya.deri !== undefined ? [boya.deri] : undefined }); Object.assign(ov, q); return kisi({ parca: P, yuz: soy, ov, sacsiz: !!k, sac: boya.sac });
}
// yeni köylüler ve oyuncular: eski liste adlarından
export function listeKind(L, r, o = {}) {
  const kiz = !!o.kiz, h = L.find(x => /^m\d/.test(x)), z = L.find(x => /^z\d/.test(x)), has = k => L.includes(k); let P; if (kiz) P = ['elbise', ...(has('ortu') ? ['ortu'] : []), ...(z === 'z2' || o.cepken ? ['cepken'] : []), ...(o.onluk ? ['onluk'] : [])]; else { P = has('cuppe') ? ['cuppe'] : has('tunik') ? ['tunik'] : TAK[+(z || 'z1')[1]].slice(); for (const k of ['z2', 'yelek', 'takke', 'bork', 'kapson', 'kurkomuz', 'muska', 'pece', 'onluk', 'sarik', 'b1', 'b3']) if (has(k) && !P.includes(k)) P.push(k); if (h) P.push(h); }
  return kisi({ beden: kiz ? 'k' : 'e', parca: P, yuz: o.yuz, ov: renkCevir(r), sac: r.sac?.[0], sacsiz: !!h || (kiz && has('ortu')) || has('bork') || has('kapson') || has('sarik'), el: o.el });
}
/* ---------- Elde ve bedende taşınanlar ---------- */
export function kusan(ch, L) { for (const o of ch.tasi || []) o.parent?.remove(o); ch.tasi = []; for (const [e, bn, mx] of L) { const s = new THREE.Mesh(esyaAg(e), esyaM()); s.castShadow = true; s.receiveShadow = true; bag(ch, bn || 'handslotr', s, mx); ch.tasi.push(s); } }
const Mb = new THREE.Matrix4(); export function bag(ch, bn, o, mx) { o.matrixAutoUpdate = false; if (mx) { const W0 = ch.baglama(bn); o.matrix.copy(Mb.copy(W0).invert()).multiply(typeof mx === 'function' ? mx({ matrixWorld: W0 }) : mx); } else o.matrix.identity(); ch.b[bn].add(o); }
export const yeniInsan = (kind, sc = 1) => { const c = new Insan(kind, sc); if (kind.el.length) kusan(c, kind.el); return c; };
export { Insan };
