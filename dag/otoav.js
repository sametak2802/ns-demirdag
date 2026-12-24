// otoav.js: kendi kendine av. Çevredeki yaratığa gider, vurur, beceri kullanır, şerbet içer, düşeni toplar, av bitince yakındaki öbeğe geçer
import { $ } from './core.js';
import { O } from './ortak.js';
import { BEC, YAR, GOREV } from './veri.js';
import { becSv } from './esya.js';
import { me, mobs, canli, olc, becer, yerde, obek } from './savas.js';
import { uzak, menzil } from './soy.js';
import { yolBul, ulas, duvar } from './yol.js';
let A = null; const CAP = 46, DUA = 'ruh deri yel goz dua kalkan kilicb kara'.split(' '), TOPLU = 'yer kasirga gok kor tufan yagmur alevok yarik kure boru ayazh od'.split(' ');
export const otoAv = () => !!A;
const tus = v => { const i = O.inp; v ? i.dn('OTO') : i.up('OTO'); }, H = (a, b) => Math.hypot(a, b);
export function otoKapat(n) { if (!A) return; A = null; tus(0); if (O.oto?.av) O.oto = null; $('#m-oto').classList.remove('acik'); if (n) O.bildir(n, 'gor'); }
export function otoDegis() { if (A) return otoKapat('Oto av kapandı'); if (O.mode !== 'oyun' || me.st === 'olu') return; if (me.bin) O.attanIn(); A = { x: me.p.x, z: me.p.z, x0: me.p.x, z0: me.p.z, ok: new Map(), kara: new Map(), f: null, bt: .4, bos: 0, ara: 0, sk: 0, tk: 0, lp: me.p.clone() }; $('#m-oto').classList.add('acik'); O.S.play('gorevAl', { vol: .5 }); O.bildir('Oto av açıldı', 'gor'); }
// görev avı: öldürülecek yaratığın türü
const isT = () => { const K = O.K, g = GOREV[K.gor.i]; return g && K.gor.d === 1 && g.h[0] === 'kes' ? g.h[1] : null; };
const kara = o => (A.kara.get(o) || 0) > O.E.time, boyu = P => { let l = 0; for (let i = 1; i < P.length; i++) l += H(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); return l; };
// arada su ya da dik yamaç yoksa düz koşulur
export function acik(x, z) { if (O.zindan) return O.zindan.acik ? O.zindan.acik(me.p.x, me.p.z, x, z) : true; if (duvar(me.p.x, me.p.z, x, z)) return false; const Y = O.W.yer, dx = x - me.p.x, dz = z - me.p.z, l = H(dx, dz), n = Math.max(1, Math.ceil(l / 1.2)); let h = Y.yuru(me.p.x, me.p.z); for (let i = 1; i <= n; i++) { const q = Y.yuru(me.p.x + dx * i / n, me.p.z + dz * i / n); if (q < -.6 || (q - h) * n / l > 1.05) return false; h = q; } return true; }
// çevrede av bitince uygun seviyede, yolu en kısa öbeğe geç
function sonraki() {
  const K = O.K, is = isT(), L = []; for (const o of obek) { if (o.reis || o.t > 0 || (A.ok.get(o) || 0) > O.E.time) continue; const sv = Math.max(...o.g.map(q => YAR[q[0]].sv)); if (sv > K.sv + 4 || sv < K.sv - 14) continue; const d = H(o.x - me.p.x, o.z - me.p.z); if (d < 12 || H(o.x - A.x0, o.z - A.z0) > 190 || !ulas(o.x, o.z)) continue; L.push([d - (is && o.g.some(q => q[0] === is) ? 80 : 0) + Math.max(0, K.sv - sv - 5) * 5, o, d]); }
  L.sort((a, b) => a[0] - b[0]); let b = null, bw = 1e9; for (const [w, o, d] of L.slice(0, 4)) { const P = yolBul(me.p.x, me.p.z, o.x, o.z); if (!P.tam) { A.ok.set(o, O.E.time + 90); continue; } const y = boyu(P), q = w + y - d; if (y > 380) { A.ok.set(o, O.E.time + 60); continue; } if (q < bw) { bw = q; b = [o, P]; } if (q < (L[L.length > 1 ? 1 : 0][0])) break; } return b;
}
const vurma = f => !canli(f) || f.muhur || f.dusuyor || f.st === 'don' || (f.av && !f.me);
function sec() {
  const K = O.K, is = isT(), L = []; for (const f of mobs) { if (vurma(f)) continue; const q = olc(f), d = q.l, m = H(f.p.x - A.x, f.p.z - A.z); if (d > (f.ygm ? 130 : 48) || (kara(f) && (d > 5 || !f.kiz)) || (m > CAP && !f.kiz && !f.ygm && !O.zindan) || f.y.sv > K.sv + 6 || (f.y.boss && !f.kiz && !f.duv) || (!f.duv && !O.zindan && !ulas(f.p.x, f.p.z))) continue; L.push([d + (f.tas ? 9 : 0) - (f.tur === is ? 12 : 0) - (f.kiz && !f.tas ? 14 : 0) + (f.ygm ? -34 : m * .12), f, d]); }
  L.sort((a, b) => a[0] - b[0]); const M = uzak() ? menzil() - 2.5 : 5; for (const [, f, d] of L.slice(0, 5)) { if (d < M || acik(f.p.x, f.p.z)) return f; if ((A.yb || 0) > O.E.time) return null; A.yb = O.E.time + .25; const P = yolBul(me.p.x, me.p.z, f.p.x, f.p.z); if (P.tam && boyu(P) < d * 1.9 + 22) { O.oto = { av: 1, yp: 1, P, i: 0, h: { x: f.p.x, z: f.p.z, r: 2 }, t: 0, lp: me.p.clone(), sk: 0 }; return f; } A.kara.set(f, O.E.time + 20); } return null;
}
function git(x, z, r, dt) {
  const o = O.oto; if (o?.av && o.yp && H(o.h.x - x, o.h.z - z) < 9 && o.i < o.P.length - 2) { o.P[o.P.length - 1] = [x, z]; o.h = { x, z, r }; } else if (!o?.av || H(o.h.x - x, o.h.z - z) > 1.2) O.oto = { av: 1, P: [[me.p.x, me.p.z], [x, z]], i: 1, h: { x, z, r }, t: 0, lp: o?.lp || me.p.clone(), sk: o?.sk || 0, kc: o?.kc, ky: o?.ky };
  const v = H(me.p.x - A.lp.x, me.p.z - A.lp.z); A.lp.copy(me.p); A.sk = v < dt * 1.2 ? A.sk + dt : Math.max(0, A.sk - dt * 2); if (A.sk > .8) { A.sk = 0; if (++A.tk > 3) { A.tk = 0; if (A.f) A.kara.set(A.f, O.E.time + 14); if (A.yr) A.kara.set(A.yr, O.E.time + 60); A.f = null; O.oto = null; return; } const P = yolBul(me.p.x, me.p.z, x, z); if (P.length > 1) O.oto = { av: 1, yp: 1, P, i: 1, h: { x, z, r }, t: 0, lp: me.p.clone(), sk: 0 }; }
}
function yetenek(f) { const D = O.D, n = mobs.reduce((s, x) => s + (canli(x) && !x.muhur && olc(x).l < 7 ? 1 : 0), 0), iri = f.y.boss || f.tas || f.duv || f.hp > (D.atk[0] + D.atk[1]) * 2.2; for (let i = 0; i < 8; i++) { const b = BEC[i], l = becSv(b.id); if (!l || me.cd[b.id] > 0 || O.K.sv < b.sv || me.ruh < b.ruh + D.ruh * .06) continue; if (b.id === 'sicra') continue; if (DUA.includes(b.id)) { if (me.bufs[b.id] || !(n || f.y.boss)) continue; } else if (b.id === 'kut' || b.id === 'cek') { if (me.hp > D.can * .68) continue; } else if (b.id === 'korku') { if (n < 4 || me.hp > D.can * .55) continue; } else if (b.id === 'kormos') { if (n < 3 && !f.y.boss) continue; } else if (TOPLU.includes(b.id) ? n < 2 && !iri : !iri) continue; becer(i); return; } }
export function otoAvTick(dt) {
  if (!A || O.mode !== 'oyun' || !dt) return; const D = O.D, i = O.inp; if (me.st === 'olu') return otoKapat('Oto av durdu'); if (me.bin) return otoKapat('Ata bindin, oto av durdu'); if (me.st === 'balik') return otoKapat(); if (O.boys) return otoKapat('Sancak savaşında oto av olmaz');
  // oyuncu kendisi oynarsa bekle, bıraktığı yerden sürdür
  if (i.move().l > .25 || i.d.M0 || i.d.Space || i.d['T:vur'] || O.fareIs?.() || (O.oto && !O.oto.av)) A.ara = O.oto && !O.oto.av ? .3 : 1.1; if (A.ara > 0) { tus(0); if (O.oto?.av) O.oto = null; if ((A.ara -= dt) <= 0) { A.x = A.x0 = me.p.x; A.z = A.z0 = me.p.z; A.f = null; A.bos = 0; } return; }
  if (!(me.pcd > 0)) { if (me.hp < D.can * .48) { const p = O.ui.potSec('can'); if (p) O.ui.ic(p); else if (me.hp < D.can * .22) return otoKapat('Can şerbetin bitti, oto av durdu'); } else if (me.ruh < D.ruh * .25) { const p = O.ui.potSec('ruh'); if (p) O.ui.ic(p); } }
  if ((A.al = (A.al || 0) - dt) < 0) { A.al = .8; i.h.KeyZ = 1; }
  let f = A.f; if (f && (vurma(f) || (me.dov && !f.kiz && !f.tas && (A.yn = (A.yn || 0) + dt) > 1))) { f = null; A.yn = 0; } if (!f) { f = A.f = sec(); A.tk = 0; A.sk = 0; A.yk = 0; A.ht = 0; A.hp = f?.hp; if (f && O.oto?.ob) O.oto = null; }
  // düşenler: saldıran yoksa önce onları topla
  if (!me.dov || !f) { let o = null, d = uzak() ? 34 : 18; for (const y of yerde) if (y.kon && !y.cek && !(y.uy > O.E.time) && !kara(y)) { const q = y.p.distanceTo(me.p); if (q < d && q > 1.7) { d = q; o = y; } } if (o && (A.yr === o || acik(o.p.x, o.p.z))) { if (A.yr !== o) { A.yr = o; A.yt = 0; A.tk = 0; } if ((A.yt += dt) > 9) A.kara.set(o, O.E.time + 60); tus(0); git(o.p.x, o.p.z, 1.2, dt); return; } if (o) A.kara.set(o, O.E.time + 30); A.yr = null; }
  if (!f) { tus(0); A.bos += dt; if (O.zindan && !O.zindan.mag) { if (A.bos > 20) otoKapat('Oto av bitti'); return; } if (O.oto?.av && O.oto.ob) { A.bos = Math.min(A.bos, 1); return; } if (O.zindan) { A.x = me.p.x; A.z = me.p.z; if (A.bos > 1) { const y = O.gorevYer(); A.bos = -2; if (y && H(y.x - me.p.x, y.z - me.p.z) > 4) O.oto = { av: 1, ob: 1, P: yolBul(me.p.x, me.p.z, y.x, y.z), i: 0, h: { x: y.x, z: y.z, r: 3.4 }, t: 0, lp: me.p.clone(), sk: 0 }; else if ((A.mb = (A.mb || 0) + 1) > 12) otoKapat('Oto av bitti'); } return; } if (A.bos > 2.2 && !(A.ob > O.E.time)) { A.ob = O.E.time + 1.5; const q = sonraki(); if (q) { const [o, P] = q; A.ok.set(o, O.E.time + 50); A.x = o.x; A.z = o.z; A.bos = 0; O.oto = { av: 1, ob: 1, P, i: 0, h: { x: o.x, z: o.z, r: 8 }, t: 0, lp: me.p.clone(), sk: 0 }; } else if (A.bos > 40) otoKapat('Çevrede avlanacak bir şey kalmadı'); } return; }
  A.bos = 0; me.hedef = f; const q = olc(f), M = uzak() ? A.yk ? 4 : menzil() - 2.5 : A.yk ? 1.4 : 2.3; if (f.hp !== A.hp) { A.hp = f.hp; A.ht = 0; } if (q.l > M) { tus(0); git(q.x, q.z, M + (f.y.r || .4) - .3, dt); return; } if (O.oto?.av) O.oto = null; tus(1); /* vuruş geçmiyorsa yaklaş, yine olmazsa bırak */ if ((A.ht += dt) > 3) { A.ht = 0; if (A.yk++) { A.kara.set(f, O.E.time + 25); A.f = null; return; } } if ((A.bt -= dt) < 0) { A.bt = .4; yetenek(f); }
}
