// kabuk.js: Android uygulamasıyla köprü (geri tuşu, ekran kenarı, klavye, pano) ve karakter taşıma kodu
import { $, clamp } from './core.js';
import { ESYA, SOY, AZAMI } from './veri.js';
import { YENI, CN, koyK } from './esya.js';
export const KB = window.NSKabuk || null; // uygulamada Kotlin tarafı verir, tarayıcıda yoktur

/* ---------- Ekran kenarı ve klavye: ölçüler uygulamadan gelir ---------- */
window.nsKenar = (sol, ust, sag, alt, kl) => {
  const s = document.documentElement.style; s.setProperty('--sol', sol + 'px'); s.setProperty('--ust', ust + 'px'); s.setProperty('--sag', sag + 'px'); s.setProperty('--alt', alt + 'px');
  document.querySelectorAll('.klv').forEach(x => { x.classList.remove('klv'); x.style.translate = ''; }); if (!kl) return;
  // yazılan kutu klavyenin altında kalmasın
  const e = document.activeElement, k = e?.closest?.('.kart,.pn'); if (!k) return; const f = e.getBoundingClientRect().bottom + 12 - (innerHeight - kl); if (f > 0) { k.classList.add('klv'); k.style.translate = `0 ${-f}px`; }
};

if (KB) { document.body.classList.add('apk'); try { window.nsKenar(...KB.kenar().split(',').map(Number), 0); } catch { /* ölçü sonra gelir */ } }
// GitHub'da daha yeni APK varsa başlıkta düğme çıkar
export function yeniBak() { const b = $('#b-surum'); let y = ''; try { y = KB?.yeni() || ''; } catch { /* eski uygulama */ } b.hidden = !y; if (y) { b.textContent = `Yeni sürüm ${y}, indir`; b.onclick = () => KB.indir(); } }

/* ---------- Karakter kodu: küçültülmüş kayıt, "NSD-..." ---------- */
const akit = (u, T) => new Response(new Blob([u]).stream().pipeThrough(new T('deflate'))).arrayBuffer().then(b => new Uint8Array(b));
export async function kodla(K) { const { yuva, ...k } = K, z = await akit(JSON.stringify(k), CompressionStream); let s = ''; for (let i = 0; i < z.length; i += 4096) s += String.fromCharCode(...z.subarray(i, i + 4096)); return 'NSD-' + btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
export async function coz(m) { // bozuk ya da yarım kod null döner
  try { const g = String(m).replace(/\s+/g, '').match(/NSD-([\w-]+)/); if (!g) return null; const s = atob(g[1].replace(/-/g, '+').replace(/_/g, '/')); return denetle(JSON.parse(new TextDecoder().decode(await akit(Uint8Array.from(s, c => c.charCodeAt(0)), DecompressionStream)))); } catch { return null; }
}
export function denetle(k) {
  if (!k || typeof k !== 'object' || k.v !== 2 || !SOY[k.soy = k.soy || 'alp']) return null; const y = YENI('Börü', k.soy), n = (a, b, c, d) => Number.isFinite(+a) ? clamp(+a, b, c) : d, es = e => e && ESYA[e.id] ? { ...e, n: Math.round(n(e.n, 1, 9999, 1)), a: Math.round(n(e.a, 0, 9, 0)) } : null, K = { ...y, ...k };
  K.ad = String(k.ad || 'Börü').trim().slice(0, 14) || 'Börü'; K.sv = Math.round(n(k.sv, 1, AZAMI, 1)); K.exp = n(k.exp, 0, 1e12, 0); K.akce = Math.round(n(k.akce, 0, 1e12, 0)); K.x = n(k.x, -768, 768, y.x); K.z = n(k.z, -768, 768, y.z); K.saat = n(k.saat, 0, 1, .31); K.sure = n(k.sure, 0, 1e9, 0);
  K.canta = Array.from({ length: CN }, (_, i) => es(Array.isArray(k.canta) ? k.canta[i] : null)); K.giy = {}; for (const t in k.giy || {}) { const e = es(k.giy[t]); if (e && ESYA[e.id].tip === t) K.giy[t] = e; } K.giy.silah = K.giy.silah || y.giy.silah; for (const a of ['st', 'gor']) K[a] = { ...y[a], ...(k[a] || {}) }; for (const a of ['bec', 'say']) K[a] = k[a] && typeof k[a] === 'object' ? k[a] : {}; return K;
}

/* ---------- Taşıma penceresi. H: { secili(), yuvalar(), koy(i, K), tik() } ---------- */
export function tasiKur(H) {
  const P = $('#tasi'), kutu = $('#ts-kod'), son = $('#ts-son'), ykb = $('#ts-getir'); let kod = '', bek = null; const kim = K => `${K.ad}, ${SOY[K.soy].ad}, seviye ${K.sv}`, de = (m, c = '') => { son.textContent = m; son.className = c; }, sif = () => { bek = null; ykb.textContent = 'Karakteri getir'; };
  $('#b-tasi').onclick = async () => { H.tik(); const K = H.secili(); P.hidden = false; kutu.value = ''; sif(); de(''); $('#ts-ver').hidden = !K; kod = ''; if (!K) return; $('#ts-a').textContent = kim(K); const b = $('#ts-kopya'); b.textContent = 'Kodu kopyala'; b.disabled = true; try { kod = await kodla(K); b.disabled = false; } catch { de('Bu tarayıcı kod çıkaramıyor. Chrome ile dener misin?', 'aci'); } };
  $('#ts-kapat').onclick = () => { H.tik(); P.hidden = true; kutu.blur(); };
  $('#ts-kopya').onclick = async e => { H.tik(); let v = 0; try { if (KB) { KB.panoya(kod); v = 1; } else { await navigator.clipboard.writeText(kod); v = 1; } } catch { kutu.value = kod; kutu.focus(); kutu.select(); try { v = document.execCommand('copy') ? 1 : 0; } catch { /* elle kopyalanır */ } if (v) { kutu.value = ''; kutu.blur(); } } e.target.textContent = v ? 'Kopyalandı' : 'Kodu kopyala'; de(v ? 'Öbür cihazda oyunu aç, Karakter taşı düğmesine bas, yapıştır.' : 'Kod aşağıdaki kutuda. Seçip kopyala.', v ? 'iyi' : ''); };
  const getir = async () => {
    const K = bek?.K || await coz(kutu.value); if (!K) { de(kutu.value.trim() ? 'Kod eksik ya da bozuk. Baştan kopyalayıp dene.' : 'Önce kodu kutuya yapıştır.', 'aci'); return; }
    if (bek) { const i = bek.i; sif(); return koy(i, K); } const Y = H.yuvalar(), a = Y.findIndex(k => k && k.ad === K.ad && k.soy === K.soy), b = Y.findIndex(k => !k);
    if (a >= 0) { bek = { K, i: a }; ykb.textContent = 'Yerine koy'; de(`Burada da ${Y[a].ad} var, seviye ${Y[a].sv}. Gelen seviye ${K.sv}. Yerine geçsin mi?`); return; } if (b < 0) { de('Üç yuvan da dolu. Önce bir karakteri sil.', 'aci'); return; } koy(b, K);
  }, koy = (i, K) => { K.yuva = i; K.t = Date.now(); koyK(K, 1); H.koy(i, K); kutu.value = ''; kutu.blur(); de(`${kim(K)} geldi. Kaldığın yerden oyna.`, 'iyi'); $('#ts-ver').hidden = true; };
  ykb.onclick = () => { H.tik(); getir(); }; kutu.oninput = sif; kutu.onkeydown = e => e.stopPropagation();
  $('#ts-yap').onclick = async () => { H.tik(); let s = ''; try { s = KB ? KB.pano() : await navigator.clipboard.readText(); } catch { /* izin yok, elle yapıştırılır */ } if (!s) { kutu.focus(); de('Kutuya basılı tut, Yapıştır de.'); return; } kutu.value = s; sif(); getir(); };
}
