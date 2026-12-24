// okeykural.js: okey masasının kuralları (ekransız). Taş: { r: renk 0-3, n: 1-10 } ya da { j: 1 } sahte okey
export const RENK = 4, EN = 10, IST = 8;
export function deste(rnd = Math.random) { const D = []; for (let r = 0; r < RENK; r++) for (let n = 1; n <= EN; n++) D.push({ r, n }); D.push({ j: 1 }, { j: 1 }); for (let i = D.length; --i > 0;) { const k = rnd() * (i + 1) | 0; [D[i], D[k]] = [D[k], D[i]]; } return D; }
// seçilen taşlar per olur mu: puanı verir, olmazsa 0
export function per(L) {
  const n = L.length; if (n < 3 || n > 6) return 0; const G = L.filter(t => !t.j), j = n - G.length; if (!G.length) return 0; let en = 0; const kat = k => k - 2;
  if (n <= RENK && G.every(t => t.n === G[0].n) && new Set(G.map(t => t.r)).size === G.length) en = G[0].n * n * kat(n);
  if (G.every(t => t.r === G[0].r) && new Set(G.map(t => t.n)).size === G.length) { const a = Math.min(...G.map(t => t.n)), b = Math.max(...G.map(t => t.n)); if (b - a + 1 <= n) { let bas = Math.min(a, EN - n + 1); while (bas > 1 && bas + n - 1 > EN) bas--; if (bas >= 1 && bas <= a && bas + n - 1 >= b && a - bas + (n - 1 - (b - bas)) + (b - a + 1 - G.length) === j) { let t = 0; for (let i = 0; i < n; i++) t += bas + i; en = Math.max(en, t * kat(n)); } } }
  return en;
}
// ıstakadaki en iyi per: { p, S: sıra numaraları }
export function enIyi(R) { let b = { p: 0, S: [] }; const n = R.length; for (let m = 7; m < 1 << n; m++) { const S = []; for (let i = 0; i < n; i++) if (m >> i & 1) S.push(i); if (S.length < 3 || S.length > 6) continue; const p = per(S.map(i => R[i])); if (p > b.p) b = { p, S }; } return b; }
