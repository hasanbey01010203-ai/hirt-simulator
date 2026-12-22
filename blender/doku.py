# Yordamsal dokular: renk + normal (webp)
import numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'varlik'); R = np.random.default_rng(5); N = 1024
yy, xx = np.mgrid[0:N, 0:N] / N
def fbm(b, sx=1, sy=1, n=N, k0=0, seed=None):     # dikişsiz fraktal gürültü (0..1)
    r = np.random.default_rng(seed if seed is not None else R.integers(1 << 30)); f = np.fft.fft2(r.normal(size=(n, n))); u, v = np.fft.fftfreq(n) * n * sx, np.fft.fftfreq(n) * n * sy; k = np.sqrt(u[None] ** 2 + v[:, None] ** 2); k[0, 0] = 1e9
    a = np.fft.ifft2(f * k ** -b * (k > k0)).real; a = (a - a.mean()) / a.std(); return np.clip(.5 + a * .2, 0, 1)
def hucre(n, seed=0, jit=.9):                    # dikişsiz worley: F1, F2, kimlik
    r = np.random.default_rng(seed); g = r.random((n, n, 2)) * jit + (1 - jit) / 2; ix, iy = (xx * n).astype(int), (yy * n).astype(int); F1 = np.full((N, N), 9.); F2 = F1.copy(); I = np.zeros((N, N), int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cx, cy = (ix + a) % n, (iy + b) % n; d = np.hypot(ix + a + g[cy, cx, 0] - xx * n, iy + b + g[cy, cx, 1] - yy * n); m = d < F1; F2 = np.where(m, F1, np.minimum(F2, d)); I = np.where(m, cy * n + cx, I); F1 = np.where(m, d, F1)
    return F1, F2, I
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def yaz(ad, C, H, k, q=80):
    C = np.clip(C, 0, 1); Image.fromarray((C * 255).astype('u1')).save(f'{O}/{ad}.webp', quality=q)
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k * N / 512; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k * N / 512; n = np.stack([-dx, dy, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(f'{O}/{ad}_n.webp', quality=q + 4); print(ad)
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
def siva():
    ince, orta, iri = fbm(.6), fbm(1.5), fbm(2.2); wx = xx + .02 * (orta - .5); F1, F2, I = hucre(4, 3); w = fbm(1.8); c = (F2 - F1) + .10 * (w - .5) + .03 * (fbm(1.0) - .5); cat = (1 - ss(.0, .012, np.abs(c))) * ss(.50, .62, iri)
    dok = ss(.70, .735, iri + .05 * (ince - .5)); g = .90 + .10 * ince - .10 * (orta - .5); akma = fbm(1.5, 1, .06); C = np.stack([g] * 3, -1) * (1 - .16 * ss(.5, .75, akma))[..., None]
    ty = np.floor(yy * 32); bx = (xx * 10 + (ty % 2) * .5) % 1; by = (yy * 32) % 1; der = np.maximum(1 - ss(.0, .05, np.minimum(bx, 1 - bx)), 1 - ss(0, .14, np.minimum(by, 1 - by))); T = mix(rgb('a4583c') * (.8 + .4 * fbm(1)[..., None]), rgb('b9b0a2'), der)
    C = mix(C, T, dok); C = C * (1 - .55 * cat)[..., None]; H = ince * .12 + orta * .25 - cat * .5 - dok * .5 - der * dok * .3; yaz('siva', C, H, 2.4)
def asfalt():
    F1, F2, I = hucre(110, 1); r = np.random.default_rng(1).random(110 * 110)[I]; b = fbm(1.9); y = ss(.60, .63, fbm(2.3, seed=9)); F, G, _ = hucre(5, 8); c = np.abs(G - F + .22 * (fbm(1.6) - .5)); cat = (1 - ss(0, .014, c)) * ss(.45, .6, fbm(2, seed=4))
    g = .235 + .16 * (r - .4) * ss(.5, .2, F1) + .07 * (b - .5) - .055 * y - .15 * cat + .05 * (fbm(.4) - .5); C = np.stack([g * 1.02, g, g * .985], -1); yaz('asfalt', C, (1 - F1) * .28 * (1 - .5 * y) + r * .1 - cat * .9 + y * .1, 1.6)
def parke():                                     # kilit parke, balıksırtı dizim
    n = 16; u, v = xx * n, yy * n; i, j = np.floor(u).astype(int), np.floor(v).astype(int); k = (i - j) % 4; fu, fv = u % 1, v % 1
    X = np.where(k == 0, fu, np.where(k == 1, fu + 1, fu)); W = np.where(k < 2, 2, 1); Y = np.where(k == 2, fv + 1, np.where(k == 3, fv, fv)); L = np.where(k < 2, 1, 2); X = np.where(k >= 2, fu, X)
    e = np.minimum(np.minimum(X, W - X), np.minimum(Y, L - Y)); id_ = np.where(k == 1, (i - 1) % n * 97 + j, np.where(k == 2, i * 97 + (j - 1) % n, i * 97 + j)) % 4099; r = np.random.default_rng(2).random(4099)[id_]; d = 1 - ss(.02, .09, e); f = fbm(.8)
    C = mix(rgb('a39a8d'), rgb('8b7f76'), ss(.3, .9, r)); C = mix(C, rgb('9c6a57'), (r > .86) * .5) * (.82 + .3 * f)[..., None]; C = mix(C, rgb('4b443c'), d * .85) * (1 - .18 * ss(.5, .75, fbm(2)))[..., None]; yaz('parke', C, ss(0, .16, e) * .8 + f * .12 + r * .1, 1.7)
def kaldirim():
    n = 4; u, v = xx * n, yy * n; e = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v % 1, 1 - v % 1)); I = (np.floor(u) * 7 + np.floor(v) * 13).astype(int) % 31; r = np.random.default_rng(3).random(31)[I]; d = 1 - ss(.006, .022, e); f, b = fbm(.7), fbm(1.9)
    a = ((u * 4) % 1 - .5) ** 2 + ((v * 4) % 1 - .5) ** 2; nok = ss(.10, .06, a) * 0; F, G, _ = hucre(3, 12); cat = (1 - ss(0, .012, np.abs(G - F + .2 * (fbm(1.7) - .5)))) * ss(.5, .6, fbm(2, seed=31))
    g = (.60 + .10 * (r - .5) + .12 * (f - .5) + .16 * (b - .5)); C = np.stack([g * 1.02, g, g * .95], -1); C = mix(C, rgb('3f3a33'), np.maximum(d * .8, cat * .7)); yaz('kaldirim', C, ss(0, .03, e) * .7 + f * .14 - cat * .5, 1.6)
def kiremit():
    n = 10; m = 12; u = xx * n; v = yy * m; fu = u % 1; fv = v % 1; I = (np.floor(u) * 17 + np.floor(v) * 101).astype(int) % 977; r = np.random.default_rng(4).random(977)[I]; H = np.sin(np.pi * np.clip(fu / .68, 0, 1)) * (fu < .68) + .25 * (fu >= .68) * np.sin(np.pi * (fu - .68) / .32) * -1; H = H + (1 - fv) * .0 + fv * .5
    C = mix(rgb('b5603c'), rgb('8a4028'), r) * (.72 + .4 * fbm(1))[..., None] * (.62 + .45 * np.clip(H, 0, 1))[..., None]; C = mix(C, rgb('5f6048'), ss(.62, .8, fbm(1.7)) * .55) * (1 - .55 * (1 - ss(0, .09, fv)))[..., None]; yaz('kiremit', C, H * .9, 2.2)
def ahsap():
    n = 6; b = np.floor(xx * n); r = np.random.default_rng(6).random(n)[b.astype(int)]; w = fbm(1.4, 1, .05); s = np.sin((xx * 60 + r * 40 + w * 16) * 2) * .5 + .5; e = np.minimum(xx * n % 1, 1 - xx * n % 1); C = mix(rgb('9a6c42'), rgb('6b4527'), s * .6 + .4 * w) * (.85 + .3 * r)[..., None]; C = C * (1 - .7 * (1 - ss(0, .02, e)))[..., None]; yaz('ahsap', C, ss(0, .03, e) + .15 * s, 1.0)
def cim():
    a, b = fbm(.35), fbm(1.7); k = fbm(.5, 1, .35); C = mix(rgb('4d6a2a'), rgb('7f9440'), ss(.25, .75, k * .6 + a * .5 - .05)); C = mix(C, rgb('8c7850'), ss(.60, .74, b) * .8) * (.7 + .55 * a)[..., None]; yaz('cim', C, k * .8 + a * .4, 1.6, 74)
def beton():
    a, b, c = fbm(.7), fbm(1.7), fbm(1.5, 1, .08); F1, _, _ = hucre(40, 9); g = .62 + .12 * (a - .5) + .22 * (b - .5) - .12 * ss(.55, .8, c); C = np.stack([g, g * .985, g * .955], -1) * (1 - .3 * (F1 < .10))[..., None]; yaz('beton', C, a * .2 + b * .3 - (F1 < .10) * .3, 1.6)
def sac():                                       # oluklu paslı sac
    s = np.sin(xx * 2 * np.pi * 16); p = ss(.55, .72, fbm(1.7) + .1 * (fbm(.8) - .5)); C = mix(rgb('9aa0a2') * (.85 + .2 * fbm(1, 1, .1))[..., None], rgb('7c4526') * (.7 + .6 * fbm(.8))[..., None], p) * (.80 + .2 * s)[..., None]; yaz('sac', C, s * .8 + p * .1, 2.2)
def su():
    H = sum(np.sin(2 * np.pi * (xx * i + yy * j) + p) / np.hypot(i, j) for i, j, p in [(2, 1, .3), (-3, 2, 1), (1, 4, 2), (5, -3, 4), (4, 6, 5), (-7, 5, 1), (9, 2, 2), (-4, 11, 3), (12, 7, 0), (-13, 9, 2)]) * .5 + fbm(1.6) * .8; yaz('su', np.stack([H] * 3, -1), H, 5)
def yaprak():                                    # saydam yaprak kümesi
    for ad, renk, bn in (('yaprak', ('4f7031', '6c8f3d', '87a84e'), 1.0), ('cam_dal', ('2f5230', '3f6a3a', '56814a'), 0)):
        S = 1024; im = Image.new('RGBA', (S, S), (90, 115, 55, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
        for i in range(900 if bn else 1500):
            a = r.random() * 6.283; q = np.sqrt(r.random()) * S * .43 * (1 + .12 * np.sin(a * 5)); x, y = S / 2 + q * np.cos(a), S / 2 + q * np.sin(a); L = r.uniform(26, 46) if bn else r.uniform(34, 60); w = L * (.30 if bn else .035); t = a + r.normal() * .9; c = rgb(renk[r.integers(3)]) * r.uniform(.62, 1.15) * (.55 + .45 * i / 900 if bn else 1)
            pts = [(x + L * u * np.cos(t) - w * v * np.sin(t), y + L * u * np.sin(t) + w * v * np.cos(t)) for u, v in ((-1, 0), (-.5, .8), (0, 1), (.55, .62), (1, 0), (.55, -.62), (0, -1), (-.5, -.8))]; d.polygon(pts, fill=tuple(int(np.clip(k, 0, 1) * 255) for k in c) + (255,))
        im.resize((512, 512), Image.LANCZOS).save(f'{O}/{ad}.webp', quality=82); print(ad)
F = [siva, asfalt, parke, kaldirim, kiremit, ahsap, cim, beton, sac, su, yaprak]
for i, f in enumerate(F):
    if i % 3 == int(sys.argv[1]): f()
