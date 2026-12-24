# uygulama simgesi: test/simge.mjs karesini renklendirir, Android boylarına böler. kullanım: python3 arac/simge.py <kare.jpg> <res klasörü> <onizleme.png>
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, res, on = sys.argv[1:4]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; n = a.shape[0]
y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
lum = (a * [.3, .59, .11]).sum(2, keepdims=True)
b = lum + (a - lum) * 1.28                                              # doygunluk
b = np.clip(b, 0, 1) ** .84                                            # biraz aç
g = np.clip(1 - y / .62, 0, 1)[..., None]; b = b * (1 - g * (1 - np.array([.60, .50, .66])))  # gök yukarı doğru koyulur
b = b * b * (3 - 2 * b) * .45 + b * .55                                 # karşıtlık
r = np.hypot((x - .5) / .30, (y - .50) / .26)[..., None]
b = 1 - (1 - np.clip(b, 0, 1)) * (1 - np.array([.62, .26, .06]) * np.exp(-r * r) * .16)  # başın arkasında kor ışığı
v = np.clip((np.hypot(x - .5, y - .5) - .30) / .42, 0, 1)[..., None]; b = b * (1 - .42 * v * v)
im = Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 60, 2))
im.paste(im.crop((585, 190, 625, 234)), (619, 190))                      # tepedeki tek yıldızı sil
for ad, k in (('xhdpi', 216), ('xxhdpi', 324), ('xxxhdpi', 432)):
    os.makedirs(f'{res}/mipmap-{ad}', exist_ok=True); im.resize((k, k), Image.LANCZOS).save(f'{res}/mipmap-{ad}/ikon_arka.webp', quality=92, method=6)
k = int(n * 72 / 108); o = (n - k) // 2; c = im.crop((o, o, o + k, o + k)); s = k * 4 // 4; m = Image.new('L', (k * 2, k * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * k - 1, 2 * k - 1), radius=int(2 * k * .23), fill=255); c.putalpha(m.resize((k, k), Image.LANCZOS)); c.resize((512, 512), Image.LANCZOS).save(on)
