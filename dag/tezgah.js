// tezgah.js: kendi pazar tezgâhın ve alplerin sıralaması. Tezgâha bıraktığını obadan geçen yapay alpler alır, sen yokken de satılır
import { clamp, fmt, seeded } from './core.js';
import { O } from './ortak.js';
import { ESYA } from './veri.js';
import { ekle, adi } from './esya.js';
import { adUret, tezFiyat, tezgah, sergi, sohbet, ER, KIZ, ON, EK, BOY } from './alpler.js';
export const KAP = 12; const ARA = 34, UZAK = 240000, tz = () => O.K.tz = O.K.tz || { L: [], n: 0, a: 0, t: Date.now() };
export const deger = e => Math.max(4, Math.round(tezFiyat({ ...e, k: .6 }) * (ESYA[e.id].y > 1 ? e.n : 1)));
const sans = (e, f) => { const o = f / deger(e); return o <= .8 ? .95 : clamp(1.72 - o * .92, .01, .95); };
export const satisHali = (e, f) => { const s = sans(e, f); return s > .7 ? 'Çabuk satılır' : s > .4 ? 'Satılır' : s > .12 ? 'Biraz bekler' : s > .04 ? 'Zor satılır' : 'Bu fiyata kimse almaz'; };
export function koyT(i, f) { const K = O.K, e = K.canta[i], T = tz(); if (!e) return; if (T.L.length >= KAP) return 'Tezgâhta yer kalmadı'; K.canta[i] = null; T.L.push({ e, f: Math.max(1, Math.round(f)) }); T.t = Date.now(); gorun(); O.kaydet?.(1); }
export function alT(i) { const T = tz(), q = T.L[i]; if (!q) return; const e = q.e; if (!ekle(e.id, e.n, e.a, e.e)) return 'Çanta dolu'; if (e.r) { const y = O.K.canta.findLast(x => x && x.id === e.id && (x.a || 0) === (e.a || 0) && !x.r); if (y) y.r = e.r; } T.L.splice(i, 1); gorun(); O.kaydet?.(1); }
function sat(i, sessiz) { const T = tz(), [q] = T.L.splice(i, 1), K = O.K; K.akce += q.f; T.n++; T.a += q.f; if (!sessiz) { const a = adUret(Math.random() < .3); O.S.play('akce'); O.bildir(`${a}, tezgâhından ${adi(q.e)}${q.e.n > 1 ? ' x' + q.e.n : ''} aldı. +${fmt(q.f)} akçe`, 'akce'); if (Math.random() < .3) sohbet('tezgah', { n: adi(q.e) }); gorun(); O.arayuz(); O.kaydet?.(1); } return q; }
// Samet'in, Börü'nün, Kaya'nın
export const nin = a => { const u = [...a.toLocaleLowerCase('tr')].filter(c => 'aeıioöuüâî'.includes(c)).pop() || 'e', k = { a: 'ı', â: 'ı', ı: 'ı', o: 'u', u: 'u', e: 'i', i: 'i', î: 'i', ö: 'ü', ü: 'ü' }[u]; return `${a}'${/[aeıioöuüâî]$/i.test(a.toLocaleLowerCase('tr')) ? 'n' : ''}${k}n`; };
let benim = null; export function tezgahKur(t) { benim = t; }
// tezgâhın önündeki kilim ve tabela
export function gorun() { if (!benim || !O.K) return; const T = tz(), t = benim; t.L = T.L.map(x => x.e).sort((a, b) => deger(b) - deger(a)); t.n.yazi = T.L.length ? `${nin(O.K.ad)} tezgâhı` : 'Kendi tezgâhını kur'; sergi(t); }
let sn = null; export function tezgahTick(dt) {
  const K = O.K; if (!K || O.mode !== 'oyun') { sn = null; return; } if (sn !== K) { sn = K; const T = tz(), g = Date.now() - T.t; let n = Math.min(90, Math.floor(g / UZAK)), k = 0, a = 0; while (n-- > 0 && T.L.length) { const i = Math.random() * T.L.length | 0; if (Math.random() < sans(T.L[i].e, T.L[i].f)) { a += sat(i, 1).f; k++; } } T.t = Date.now(); T.s = K.sure + ARA; gorun(); if (k) O.sc.wait(3).then(() => { if (O.K === K) { O.S.play('akce'); O.bildir(`Sen yokken tezgâhından ${k} eşya satıldı, +${fmt(a)} akçe`, 'akce'); O.arayuz(); } }); return; }
  const T = tz(); if (K.sure < (T.s || 0)) return; T.s = K.sure + ARA * (.7 + Math.random() * .6); T.t = Date.now(); if (!T.L.length || O.yapayKapali) return; const i = Math.random() * T.L.length | 0; if (Math.random() < sans(T.L[i].e, T.L[i].f)) sat(i);
}
/* ---------- Sıralama: yapay alplerle yarış ---------- */
export function sirala() { const K = O.K; K.sr = K.sr || (Math.random() * 1e6 | 0) + 1; const r = seeded(K.sr), sec = L => L[r() * L.length | 0], L = [], t = K.sure / 3600; for (let i = 0; i < 44; i++) { const k = r() < .3, b = 2 + 55 * Math.pow(1 - i / 44, 1.35) + r() * 2, h = .012 + r() * .07, s = b + (59.5 - b) * (1 - Math.exp(-t * h * (1.4 - b / 60))); L.push({ ad: sec(ON) + sec(k ? KIZ : ER) + sec(EK), boy: sec(BOY), soy: ['alp', 'okcu', 'kam', 'lanetli'][r() * 4 | 0], sv: Math.min(59, Math.floor(s)), x: s % 1 }); } L.push({ ad: K.ad, boy: K.boy?.ad || '', soy: K.soy, sv: K.sv, x: 1, ben: 1 }); return L.sort((a, b) => b.sv - a.sv || b.x - a.x); }
export const siram = () => sirala().findIndex(x => x.ben) + 1;
let es = 0; export function siraBak() { const n = siram(); if (es && O.K === esK && n < es) O.sc.wait(2.4).then(() => O.bildir(`Sıralamada ${n}. oldun`, 'gor')); es = n; esK = O.K; } let esK = null;
