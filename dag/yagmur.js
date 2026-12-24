// yagmur.js: Yada yağmuru. Gök ara ara yarılır, çevreye altı taş birden düşer; süre bitmeden ne kadar çoğunu kırarsan ödül o kadar büyür
import { rnd, pick, fmt, clamp } from './core.js';
import { O } from './ortak.js';
import { RUH, olcek } from './veri.js';
import { ekle, expKazan, adi } from './esya.js';
import { me, mobs, taslar, canli, tasDusur, kaldir, dus } from './savas.js';
import { kutu, SEV, KAPI } from './baskin.js';
import { ulas } from './yol.js';
import { ring, puff, zemin } from './efekt.js';
import { V } from './core.js';
const N = 6, SURE = 240, dk = t => `${t / 60 | 0}:${String(t % 60 | 0).padStart(2, '0')}`; let y = null; export const yagmur = () => y;
export function yagmurBasla() {
  const K = O.K, Y = O.W.yer; let cx = me.p.x, cz = me.p.z, ic = 20, dis = 62; if (Math.hypot(cx, cz - 330) < 104) { const g = KAPI.reduce((a, b) => Math.hypot(b[1] - cx, b[2] - cz) < Math.hypot(a[1] - cx, a[2] - cz) ? b : a); cx = g[1] + g[3] * 62; cz = g[2] + g[4] * 62; ic = 4; dis = 52; }
  const P = []; for (let i = 0; i < 500 && P.length < N; i++) { const a = rnd(6.28), d = rnd(ic, i < 250 ? dis : dis + 40), x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (Math.abs(x) > 640 || Math.abs(z) > 680 || Y.h(x, z) < 1 || Y.egim(x, z) > .36 || Math.hypot(x, z - 330) < 86 || Y.yol(x, z) > .3 || Y.lav(x, z) > .05 || !ulas(x, z) || P.some(p => Math.hypot(p[0] - x, p[1] - z) < 13) || taslar.some(t => Math.hypot(t.p.x - x, t.p.z - z) < 13)) continue; P.push([x, z]); }
  if (P.length < 4) { K.ygm = K.sure + 90; return 0; }
  const U = SEV.find(s => K.sv < s[0])[1]; U.forEach((t, i) => olcek('ygm' + i, t, Math.max(2, K.sv + i - 1), { k: [.85, .95, .45, .6], kizgin: 30 }));
  const r = y = { L: [], t: 0, n: P.length, s: 'dus' }; O.S.play('ejder', { vol: .5, rate: .5 }); O.S.play('boru', { vol: .7 }); O.duyur('Gök yarıldı! Yada yağıyor'); O.sohbet('yagmur'); O.sc.wait(1.2).then(() => O.bildir('Süre bitmeden bütün taşları kır', 'gor'));
  P.forEach(([x, z], i) => O.sc.wait(1.8 + i * .95).then(() => { if (y !== r) return; const sv = clamp(K.sv + Math.round(rnd(-1, 2)), 2, 58), f = tasDusur(['Gök Yadası', sv, 'gok', ['ygm0', 'ygm1'], 0xffb13a], x, z, 1); f.ygm = 1; f.hp = f.max = Math.round(f.max * .5); f.y.exp = Math.round(f.y.exp * .55); r.L.push(f); O.W.gu.fl.value = .45; if (i === P.length - 1) r.s = 'kir'; })); return 1;
}
function bitir(k) {
  const K = O.K, r = y; y = null; kutu(); K.ygm = K.sure + rnd(1200, 1750); const n = r.L.filter(f => f.yok).length; for (const f of r.L) if (!f.yok) { puff(V(f.p.x, f.p.y + 1.4, f.p.z), 22, 2, zemin(f.p.x, f.p.z)); O.W.s.remove(f.g); O.W.s.remove(f.isik); f.col.off = 1; f.yok = 1; const i = taslar.indexOf(f); if (i >= 0) taslar.splice(i, 1); }
  for (const f of mobs) if (f.tur?.startsWith?.('ygm') && canli(f) && f.p.distanceTo(me.p) > 26) kaldir(f); if (!k) return; if (!n) return O.duyur('Yada yağmuru dindi');
  const h = n >= r.n, s = K.sv, p = Math.round((30 + s * 12 + s * s * 1.6) * n * (h ? 1.5 : 1)), e = expKazan(Math.round((10 + s * 8.5 + s * s * 1.05) * n * (h ? 1.3 : .8))); K.akce += p; K.un = (K.un || 0) + (h ? 2 : n > 3 ? 1 : 0); K.say.ygm = (K.say.ygm || 0) + 1; O.S.play('zafer'); O.duyur(h ? 'Yağan bütün taşları kırdın!' : `Yağmur dindi, ${n} taş kırdın`); O.bildir(`+${fmt(p)} akçe, +${fmt(e || 0)} tecrübe${h ? ', +2 ün' : ''}`, 'akce');
  const L = [{ id: 'yada_kirigi', n: n * 2, a: 0 }]; if (n > 2) L.push({ id: pick(Object.keys(RUH)), n: 1, a: h && s > 24 ? 1 : 0 }); if (h) L.push({ id: s >= 18 && Math.random() < .5 ? 'kitap' : 'ata_muhru', n: 1, a: 0 }, { id: 'efsun', n: 1, a: 0 }); for (const x of L) { if (ekle(x.id, x.n, x.a, x.e)) O.bildir(`${adi(x)}${x.n > 1 ? ' x' + x.n : ''} alındı`, 'gor'); else dus(me.p.clone().add(V(0, 1.2, 0)), x); } ring(me.p, 10, 1.1, [6, 3.4, .8]); O.arayuz(); O.kaydet(1);
}
export function yagmurTick(dt) {
  const K = O.K; O.yagiyor = y ? 1 : 0; if (!K || O.mode !== 'oyun') { if (y && O.mode === 'baslik') { for (const f of y.L) if (!f.yok) { O.W.s.remove(f.g); O.W.s.remove(f.isik); f.col.off = 1; f.yok = 1; const i = taslar.indexOf(f); if (i >= 0) taslar.splice(i, 1); } y = null; kutu(); } return; }
  if (!y) { if (K.ygm === undefined) K.ygm = Math.max(K.sure + 200, 840); if (K.sv < 4 || K.sure < K.ygm) return; if (O.zindan || O.boys || O.akin || O.reis || me.p.y > 140 || me.st === 'olu') { K.ygm = K.sure + 40; return; } yagmurBasla(); return; }
  if (O.zindan || O.boys) return bitir(0); y.t += dt; const k = y.L.filter(f => f.yok).length, kal = Math.max(0, SURE - y.t); kutu('Yada yağmuru', y.s === 'dus' ? 'Taşlar düşüyor' : `${k} / ${y.n} taş kırıldı, ${dk(kal)}`); if (y.s === 'kir' && (k >= y.n || kal <= 0)) { if (!y.bt) y.bt = y.t + 1.6; else if (y.t > y.bt) bitir(1); }
}
