# kaya_doku.py: zemin_c / zemin_n içindeki 5. (boz kaya) ve 7. (kızıl kaya) katmanı yeniden çizer: kırık yüzler, raflar, çatlaklar
import sys; sys.path.insert(0, 'blender')
from texlib import *
from scipy.spatial import cKDTree
N = 512; O = 'dag/assets/'; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
def yuz(nx, ny, seed, egx, egy, basamak, wx, wy, jit=.9):
    """eğik kırık yüzler: yükseklik, kenara uzaklık, hücre kimliği (hepsi döşenir)"""
    r = np.random.default_rng(seed); g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2) + .5 + (r.random((nx * ny, 2)) - .5) * jit + np.array([[0, 0]]); g[:, 0] += (np.arange(len(g)) // nx % 2) * .5; n = len(g)
    P = np.concatenate([g + [a * nx, b * ny] for a in (-1, 0, 1) for b in (-1, 0, 1)]); I = np.tile(np.arange(n), 9)
    qx = (xx + wx) / N * nx; qy = (yy + wy) / N * ny; d, i = cKDTree(P).query(np.stack([qx, qy], -1).reshape(-1, 2), k=2, workers=-1); c = P[i[:, 0]]; k = I[i[:, 0]]
    dx = (qx.ravel() - c[:, 0]); dy = (qy.ravel() - c[:, 1]); ex = (r.random(n) - .5) * egx; ey = (r.random(n) - .5) * egy[1] + egy[0]; b = r.random(n) * basamak
    h = b[k] + ex[k] * dx + ey[k] * dy; return h.reshape(N, N).astype(np.float32), (d[:, 1] - d[:, 0]).reshape(N, N).astype(np.float32), k.reshape(N, N), r.random(n)
def kaya(seed, renk, sicak, kat=0):
    w1, w2 = fn(N, 2.2, seed) * 7, fn(N, 2.2, seed + 1) * 5; s1, s2 = fn(N, 1.6, seed + 2) * 2.2, fn(N, 1.6, seed + 3) * 1.6
    A, ea, ka, ra = yuz(4, 8, seed + 4, 1.1, (.55, .9), 1.5, w1, w2); B, eb, kb, rb = yuz(9, 17, seed + 5, 1.0, (.35, .9), 1.0, w1 + s1, w2 + s2); C_, ec, kc, rc = yuz(23, 40, seed + 6, .9, (.2, .9), .9, w1 + s1 * 2, w2 + s2 * 2)
    gr = fn(N, .55, seed + 7, lo=24); ir = fn(N, 1.5, seed + 8); pz = fn(N, 1.1, seed + 12, lo=10); ct = S(.075, .012, ea + .016 * pz) * S(-.2, .7, ir); cm = S(.075, .015, eb + .02 * pz) * S(-.1, .8, fn(N, 1.5, seed + 9))
    h = .80 * A + .40 * B + .17 * C_ + .030 * gr + .10 * pz + .25 * ir - .42 * ct - .17 * cm; h = blur(h, .6); g = h - blur(h, 9); g /= g.std(); g2 = h - blur(h, 2.2); g2 /= g2.std()
    dik = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5; isik = np.clip(dik / (np.abs(dik).mean() * 3), -1, 1)   # yukarı bakan raf aydınlık
    v = .392 * (1 + .13 * (ra[ka] - .5) * 2 + .10 * (rb[kb] - .5) * 2 + .07 * (rc[kc] - .5) * 2) * (1 + .15 * isik) * (1 + .055 * np.clip(g, -2.2, 2)) * (1 + .045 * np.clip(g2, -2, 2.4)) * (1 - .60 * blur(ct, .7)) * (1 - .40 * blur(cm, .6)) * (1 + .035 * gr)
    ak = fn(N, 1.3, seed + 10, aniso=(1, .16)); v *= 1 - .13 * S(.5, 1.8, ak)   # su izleri
    c = np.dstack([v * renk[0], v * renk[1], v * renk[2]]); t = S(.2, 1.5, fn(N, 1.7, seed + 11) + (rb[kb] - .5) * 1.6)[..., None] * .55; c = c * (1 - t) + np.dstack([v * sicak[0], v * sicak[1], v * sicak[2]]) * t
    return c, h, ct
def kizil(seed):
    c0, h0, ct = kaya(seed, (1.55, 1.02, .70), (1.75, 1.22, .86)); w = fn(N, 2.0, seed + 20) * .030; y = yy / N; ly = sum(np.sin((y * k + w * k + p) * 2 * np.pi) * a for k, p, a in ((5, .2, .5), (11, .6, .35), (23, .1, .22))); st = np.tanh(ly * 2.6)
    t = S(-.9, .9, st)[..., None]; c = c0 * (1 - t) * np.array([.90, .80, .74]) + c0 * t * np.array([1.10, 1.14, 1.20]); q = S(.55, .95, np.abs(np.gradient(st, axis=0)) * 9); c *= 1 - .16 * q[..., None]; return c, h0 * .8 + st * .55
cc = cv2.imread(O + 'zemin_c.jpg')[..., ::-1].astype(np.float32) / 255; nn = cv2.imread(O + 'zemin_n.jpg')[..., ::-1].astype(np.float32) / 255; yedek = '/tmp/zemin_yedek'
import os
if not os.path.exists(yedek + '_c.npy'): np.save(yedek + '_c.npy', cc); np.save(yedek + '_n.npy', nn)
cc = np.load(yedek + '_c.npy'); nn = np.load(yedek + '_n.npy')
def koy(i, c, h, k, ort):
    c = c * (np.array(ort) / c.reshape(-1, 3).mean(0)); h = (h - np.percentile(h, .5)) / (np.percentile(h, 99.5) - np.percentile(h, .5)); h = np.clip(h, 0, 1); q = normal(h, k); cc[i * N:(i + 1) * N] = np.clip(c, 0, 1); nn[i * N:(i + 1) * N] = np.dstack([q[..., 0], q[..., 1], h])
c, h, _ = kaya(120, (1.0, .985, .965), (1.06, .97, .84)); koy(5, c, h, 11, (.392, .384, .370)); c2, h2 = kizil(160); koy(7, c2, h2, 11, (.652, .423, .286))
save(O + 'zemin_c.jpg', cc, 88); save(O + 'zemin_n.jpg', nn, 87)
save('test/kaya.jpg', np.hstack([np.tile(cc[5 * N:6 * N], (1, 1, 1)), cc[7 * N:8 * N], nn[5 * N:6 * N]]), 88)
print(cc[5 * N:6 * N].mean((0, 1)), cc[5 * N:6 * N].std((0, 1)), os.path.getsize(O + 'zemin_c.jpg'), os.path.getsize(O + 'zemin_n.jpg'))
