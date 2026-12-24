// canta.js: çanta ve oba sandığı. Eşyayı tut sürükle: yer değiştir, üst üste koy, kuşan, yere at; böl, kilitle, düzenle
import { $, fmt } from './core.js';
import { O } from './ortak.js';
import { ESYA, YUVA, RUH } from './veri.js';
import { CN, esTip, giy, cikar, hesap, bosluk, uyar, adi, renk, YENIE } from './esya.js';
import { ikon } from './ikon.js';
import { kutu, bilgi, sat, dug, h, ciz, kullan, bildir, secme } from './arayuz.js';
import { me } from './savas.js';

const SN = 45, coz = k => { const [t, i] = k.split(':'); return { t, i: t === 'g' ? i : +i }; }, dizi = t => t === 'c' ? O.K.canta : t === 'd' ? (O.K.sandik = O.K.sandik || Array(SN).fill(null)) : O.K.giy, al = k => { const q = coz(k); return dizi(q.t)[q.i] || null; }, koy = (k, e) => { const q = coz(k); dizi(q.t)[q.i] = e; }, yig = e => ESYA[e.id].y || 1;
const ayni = (a, b) => a.id === b.id && yig(a) > 1 && (a.a || 0) === (b.a || 0) && !(a.e || []).length && !(b.e || []).length;
let S = null, son = null, onay = '', us = null;

/* ---------- Taşıma kuralları ---------- */
const kus = () => { hesap(); O.giyin?.(); O.arayuz?.(); O.kaydet?.(); };
export function tasi(a, b, n = 0) { // -> hata yazısı ya da 0
  if (a === b) return 0; const x = al(a), y = al(b), A = coz(a), B = coz(b); if (!x) return 0;
  if (B.t === 'g') { if (!esTip(ESYA[x.id].tip) || ESYA[x.id].tip !== B.i) return 'Bu oraya takılmaz'; if (A.t === 'c') { const r = giy(A.i); if (!r) O.S.play('giy'); return r || 0; } const j = O.K.canta.indexOf(null); if (j < 0) return 'Çantada boş yer yok'; O.K.canta[j] = x; koy(a, null); const r = giy(j); koy(a, O.K.canta[j]); O.K.canta[j] = null; if (!r) O.S.play('giy'); return r || 0; }
  if (A.t === 'g') { const uy = y && ESYA[y.id].tip === A.i; if (uy) { if (B.t === 'c') { const r = giy(B.i); if (!r) O.S.play('giy'); return r || 0; } return tasi(b, a); } if (A.i === 'silah') return 'Silahsız gezilmez'; let h_ = b; if (y) { const j = dizi(B.t).indexOf(null); if (j < 0) return 'Boş yer yok'; h_ = B.t + ':' + j; } O.K.giy[A.i] = null; koy(h_, x); kus(); O.S.play('giy', { vol: .7 }); return 0; }
  if (n && n < x.n && !y) { x.n -= n; koy(b, { ...x, n, k: undefined }); O.S.play('topla', { vol: .5 }); O.kaydet?.(); return 0; }
  if (y && ayni(x, y) && y.n < yig(y)) { const q = Math.min(n || x.n, yig(y) - y.n); y.n += q; x.n -= q; if (x.n <= 0) koy(a, null); } else { koy(a, y); koy(b, x); } O.S.play('topla', { vol: .5, rate: 1.05 }); O.arayuz?.(); O.kaydet?.(); return 0;
}
export function at(k) { const e = al(k), q = coz(k); if (!e) return 0; if (e.k) return 'Bu eşya kilitli'; if (q.t === 'g') return q.i === 'silah' ? 'Silahsız gezilmez' : 'Önce çantana al'; koy(k, null); O.yereAt?.(e); O.S.play('topla', { rate: .8 }); O.arayuz?.(); O.kaydet?.(); return 0; }
const SIRA = ['silah', 'zirh', 'kask', 'kolye', 'bilezik', 'cizme', 'pot', 'ruhtasi', 'kagit'];
export function duzenle(t = 'c') { // yığınları birleştir, türe göre diz; kilitliler yerinde kalır
  const D = dizi(t), sabit = D.map(e => e && e.k ? e : null), L = D.filter(e => e && !e.k); for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j]; if (a.n > 0 && b.n > 0 && ayni(a, b)) { const q = Math.min(b.n, yig(a) - a.n); a.n += q; b.n -= q; } } const no = e => { const i = SIRA.indexOf(ESYA[e.id].tip); return i < 0 ? 20 : i; }, M = L.filter(e => e.n > 0).sort((a, b) => no(a) - no(b) || (ESYA[b.id].sv || 0) - (ESYA[a.id].sv || 0) || (b.a || 0) - (a.a || 0) || (a.id < b.id ? -1 : a.id > b.id ? 1 : b.n - a.n)); let i = 0; for (let j = 0; j < D.length; j++) D[j] = sabit[j] || (i < M.length ? M[i++] : null); O.S.play('giy', { vol: .6, rate: 1.1 }); O.kaydet?.();
}

/* ---------- Çizim ---------- */
const yer = new WeakMap(); // eşya -> ekrandaki son yeri (kayarak yerleşsin)
function goz(k, bos) { const e = al(k), b = kutu(e, { bos, s: secme()?.k === k }); b.dataset.k = k; if (e) { b._e = e; if (e.k) b.append(h('b', 'kl')); if (YENIE.has(e)) b.classList.add('yn'); } return b; }
function izgara(t, n) { const g = h('div', 'izgara dz'); for (let i = 0; i < n; i++) g.append(goz(t + ':' + i)); return g; }
function kart(D) { // seçili ya da üzerine gelinen eşyanın bilgisi
  const s = secme(), k = us || s?.k, e = k && al(k), c = h('div', 'esk'); if (!e) return c; const q = coz(k), I = ESYA[e.id]; c.append(bilgi(e)); if (us && us !== s?.k) { c.classList.add('ust'); return c; } const b = h('div', 'sira'), son_ = () => { secme(null); ciz(); };
  if (q.t === 'g') { if (q.i !== 'silah') b.append(dug('Çıkar', () => { const r = cikar(q.i); r ? bildir(r, 'aci') : O.S.play('giy'); son_(); })); }
  else { if (q.t === 'c') { if (esTip(I.tip)) { const g = dug('Kuşan', () => { kullan(q.i); son_(); }, 'ana'); g.disabled = !uyar(I); b.append(g); } else if (I.tip === 'pot' || I.tip === 'ruhtasi' || 'donus efsun ata_muhru'.includes(e.id)) b.append(dug(I.tip === 'ruhtasi' ? 'Tak' : 'Kullan', () => kullan(q.i), 'ana')); }
    if (D) b.append(dug(q.t === 'c' ? 'Sandığa koy' : 'Çantaya al', () => { hizli(k); }, 'ana')); if (e.n > 1) b.append(dug('Böl', () => bolme(c, k, e))); b.append(dug(e.k ? 'Kilidi aç' : 'Kilitle', () => { e.k = e.k ? undefined : 1; O.S.play('tik', { vol: .5 }); O.kaydet?.(); ciz(); })); if (q.t === 'c') { const a = dug('Yere at', () => { const r = at(k); if (r) return bildir(r, 'aci'); son_(); }); a.disabled = !!e.k; b.append(a); } }
  c.append(b); return c;
}
function bolme(c, k, e) { c.querySelector('.bol')?.remove(); const d = h('div', 'bol'), r = h('input'), t = h('b', '', ''), yz = () => { t.textContent = `${e.n - r.value} + ${r.value}`; }; r.type = 'range'; r.min = 1; r.max = e.n - 1; r.value = Math.floor(e.n / 2); r.oninput = yz; yz(); r.setAttribute('aria-label', 'Kaç tanesi ayrılsın'); d.append(r, t, dug('Ayır', () => { const q = coz(k), j = dizi(q.t).indexOf(null); if (j < 0) return bildir('Boş yer yok', 'aci'); tasi(k, q.t + ':' + j, +r.value); ciz(); }, 'ana')); c.append(d); }
const hizli = k => { const q = coz(k), e = al(k), t = q.t === 'c' ? 'd' : 'c', D = dizi(t); if (!e) return; let r = 0; for (let j = 0; j < D.length && al(k); j++) if (D[j] && ayni(D[j], e) && D[j].n < yig(e)) tasi(k, t + ':' + j); if (al(k)) { const j = D.indexOf(null); r = j < 0 ? 'Boş yer yok' : tasi(k, t + ':' + j); } if (r) bildir(r, 'aci'); secme(null); ciz(); };
function alt(yaz) { const p = h('div', 'para'); p.append(h('i'), h('b', '', fmt(O.K.akce)), h('span', '', 'akçe'), h('em', '', yaz)); return p; }
export function cantaCiz(G, BAS) {
  BAS.textContent = 'Çanta'; const K = O.K, D = O.D, d = h('div', 'cnt'), sol = h('div', 'ustun'); for (const y in YUVA) sol.append(goz('g:' + y, YUVA[y])); const oz = h('div', 'ozt'); oz.append(sat('Vuruş', `${fmt(D.atk[0])}-${fmt(D.atk[1])}`), sat('Savunma', fmt(D.def)), sat('Can', fmt(D.can))); sol.append(oz);
  const sag = h('div', 'cs'); const u = alt(`${CN - bosluk()} / ${CN}`); u.append(dug('Düzenle', () => { duzenle(); ciz(); }, 'kck')); sag.append(izgara('c', CN), u); d.append(sol, sag); G.append(d, kart(0)); bagla(G, d); kay(d);
}
export function sandikCiz(G, BAS) {
  BAS.textContent = 'Sandığım'; const d = h('div', 'cnt iki'), s1 = h('div', 'cs'), s2 = h('div', 'cs'), D = dizi('d'), n = D.filter(Boolean).length, u1 = h('div', 'para'), u2 = alt(`${CN - bosluk()} / ${CN}`); u1.append(h('span', '', 'Sandık'), h('em', '', `${n} / ${SN}`), dug('Düzenle', () => { duzenle('d'); ciz(); }, 'kck')); u2.append(dug('Düzenle', () => { duzenle(); ciz(); }, 'kck')); s1.append(u1, izgara('d', SN)); s2.append(u2, izgara('c', CN)); d.append(s1, s2); G.append(d, kart(1)); bagla(G, d); kay(d);
}
function kay(d) { // yer değiştiren eşya eski yerinden kayarak gelir
  requestAnimationFrame(() => { for (const b of d.querySelectorAll('.kt')) if (b._e) { const r = b.getBoundingClientRect(), o = yer.get(b._e); if (o && Math.hypot(o[0] - r.left, o[1] - r.top) > 3 && o[2] > performance.now() - 6e4) { const i = b.querySelector('.ik'); i?.animate([{ transform: `translate(${o[0] - r.left}px,${o[1] - r.top}px)`, zIndex: 3 }, { transform: 'none' }], { duration: 190, easing: 'cubic-bezier(.2,.8,.3,1)' }); } yer.set(b._e, [r.left, r.top, performance.now()]); } });
}

/* ---------- Tut, sürükle, bırak ---------- */
function bagla(G, d) {
  const kutuBul = (x, y) => document.elementFromPoint(x, y)?.closest?.('.cnt .kt'), P = $('#pencere');
  d.onpointerdown = e => { if (e.button === 2 || S) return; const k = e.target.closest('.kt'); const ka = d.closest('#p-ic'); S = { id: e.pointerId, x: e.clientX, y: e.clientY, k: k?.dataset.k, el: k, t: performance.now(), tch: e.pointerType !== 'mouse', kap: ka, st: ka.scrollTop, sh: e.shiftKey }; if (k && al(S.k) && YENIE.has(al(S.k))) { YENIE.delete(al(S.k)); k.classList.remove('yn'); } };
  d.oncontextmenu = e => { e.preventDefault(); const k = e.target.closest('.kt')?.dataset.k; if (!k || S?.tch) return; cift(k); };
  d.onpointerover = e => { if (e.pointerType !== 'mouse' || S) return; const k = e.target.closest('.kt')?.dataset.k, v = k && al(k) ? k : null; if (v !== us) { us = v; G.querySelector('.esk')?.replaceWith(kart(d.classList.contains('iki'))); } }; d.onpointerleave = () => { if (us) { us = null; G.querySelector('.esk')?.replaceWith(kart(d.classList.contains('iki'))); } };
  if (bagla.var) return; bagla.var = 1;
  addEventListener('pointermove', e => { if (!S || e.pointerId !== S.id) return; const dx = e.clientX - S.x, dy = e.clientY - S.y, l = Math.hypot(dx, dy); if (!S.g) { if (l < 7) return; const kay_ = S.kap.scrollHeight > S.kap.clientHeight + 4; if (S.kyd || !S.k || !al(S.k) || (S.tch && kay_ && Math.abs(dy) > Math.abs(dx) * 1.4 && performance.now() - S.t < 170)) { S.kyd = 1; if (S.tch) S.kap.scrollTop = S.st - dy; return; }
      const x = al(S.k), g = h('div', 'kt tut ' + renk(x)), i = h('i', 'ik'); g.append(i); document.body.append(g); ikon(i, x.id); if (x.n > 1) g.append(h('s', '', x.n)); S.g = g; S.el?.classList.add('gidiyor'); document.body.classList.add('tasima'); O.inp.buzz(12); O.S.play('topla', { vol: .35, rate: 1.2 }); us = null; for (const b of document.querySelectorAll('.cnt .ustun .kt')) if (ESYA[x.id].tip === coz(b.dataset.k).i) b.classList.add('uyar'); }
    S.g.style.transform = `translate(${e.clientX - 30}px,${e.clientY - (S.tch ? 54 : 30)}px) rotate(${Math.max(-9, Math.min(9, e.movementX || 0))}deg)`; const b = kutuBul(e.clientX, e.clientY - (S.tch ? 20 : 0)); if (b !== S.b) { S.b?.classList.remove('hedef'); S.b = b; b?.classList.add('hedef'); } S.g.classList.toggle('at', !b && !P.querySelector('.pn').contains(document.elementFromPoint(e.clientX, e.clientY))); });
  const bit = e => { if (!S || e.pointerId !== S.id) return; const s = S; S = null; document.body.classList.remove('tasima'); for (const b of document.querySelectorAll('.cnt .uyar')) b.classList.remove('uyar');
    if (s.g) { const x = al(s.k), r0 = s.g.getBoundingClientRect(), d_ = s.g.classList.contains('at'), hd = s.b?.dataset.k; s.g.remove(); if (e.type === 'pointercancel' || !x) return ciz(); yer.set(x, [r0.left, r0.top, performance.now()]); let r = 0; if (hd) { r = s.sh && x.n > 1 && !al(hd) ? tasi(s.k, hd, Math.floor(x.n / 2)) : tasi(s.k, hd); if (!r && hd !== s.k) secme({ k: hd }); } else if (d_) { if (coz(s.k).t !== 'c') r = 'Önce çantana al'; else if (deger_(x) && onay !== s.k + x.id) { onay = s.k + x.id; r = 'Değerli eşya. Atmak için bir daha dışarı bırak'; } else { onay = ''; r = at(s.k); secme(null); } } if (r) { bildir(r, 'aci'); O.S.play('tik', { rate: .6 }); O.inp.buzz(40); } ciz(); return; }
    if (s.kyd || !s.k || e.type === 'pointercancel') return; const x = al(s.k), t = performance.now(); if (x && son && son.k === s.k && t - son.t < 340) { son = null; cift(s.k); return; } son = { k: s.k, t }; secme(x ? { k: s.k } : null); us = null; O.S.play('tik', { vol: .3 }); ciz(); };
  addEventListener('pointerup', bit); addEventListener('pointercancel', bit);
}
const deger_ = e => (e.a || 0) >= 4 || (e.e || []).length > 0 || RUH[e.id] || ESYA[e.id].tip === 'kagit';
function cift(k) { const q = coz(k), e = al(k); if (!e) return; if (document.querySelector('.cnt.iki') && q.t !== 'g') return hizli(k); if (q.t === 'g') { const r = cikar(q.i); r ? bildir(r, 'aci') : O.S.play('giy'); secme(null); return ciz(); } kullan(q.i); }
