from insan import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
def kel(P):                                 # kulaksız kafa alanı
    d = ell(P, (-.014, 0, .036), (.097, .0755, .089)); d = smin(d, ell(P, (.016, 0, -.028), (.069, .060, .080)), .035)
    d = smin(d, cone(P, (-.006, .050, -.050), (.058, .012, -.099), .019, .015), .030); d = smin(d, ell(P, (.064, 0, -.100), (.017, .020, .015)), .022)
    d = smin(d, ell(P, (.066, 0, -.053), (.022, .031, .025)), .018); return smin(d, cone(P + V(0, 0, HC), (-.024, 0, 1.40), (-.006, 0, 1.56), .057, .0515), .03)
FI = np.radians([0, 25, 45, 62, 78, 88, 100, 125, 180]); HZ = np.array([.078, .076, .062, .050, .004, -.004, .012, -.022, -.052])
def cizgi(p, on=0, ense=0, yan=0):
    f = np.abs(np.arctan2(p[:, 1], p[:, 0] + .005)); z = np.interp(f, FI, HZ)
    return z + on * (1 - ss(.5, 1.0, f)) + ense * ss(1.7, 2.3, f) + yan * np.exp(-((f - 1.42) / .22) ** 2)
def tel(p, f=95, a=.0016):                  # öne-arkaya taranmış tel kabartısı
    an = np.arctan2(p[:, 1], p[:, 2] + .01); n = noise(p * V(18, 40, 40)); return a * np.sin(an * f * .16 * 6.28 / 6.28 + n * 2.2) + a * .6 * np.sin(an * f * .39 + n * 4)
def sac(ad, T, on=0, ense=0, yan=0, ek=None, h=.0031, hd=3000, alt=None, tl=.0016, lo=(-.19, -.15, 1.47), hi=(.16, .15, 1.86)):
    def f(P):
        p = P - V(0, 0, HC); q = ay(p); zl = cizgi(q, on, ense, yan); m = p[:, 2] - zl; on_ = ss(.02, .06, p[:, 0]); t = T(p, q) * (ss(-.002, .018, m) * (1 - on_) + np.sqrt(np.clip((m + .002) / .046, 0, 1)) * on_) + tel(p, 95, tl) * ss(0, .03, m) - .0035 * (1 - ss(-.006, .005, m)) - .02 * (1 - ss(-.03, -.006, m))
        d = kel(q) - t
        return d if ek is None else ek(p, q, d)
    def sil(P):
        p = P - V(0, 0, HC); q = ay(p); b = kel(q) < -.0012
        return b if ek is None else b & (p[:, 0] < 9)
    parca(ad, f, lo, hi, h, hd, 800, sil=sil, kafali=True)
g = lambda x, s: np.exp(-(x / s) ** 2)
ust = lambda q: ss(.055, .095, q[:, 2])      # tepe maskesi
SAC = {
 'kisa': dict(T=lambda p, q: .007 + .007 * ust(q)), 'numara': dict(T=lambda p, q: .0030 + 0 * p[:, 0], tl=.0003),
 'fade': dict(T=lambda p, q: .0028 + .019 * ss(.060, .085, q[:, 2]) + .006 * g(p[:, 0] - .06, .04) * ust(q), tl=.0018),
 'jole': dict(T=lambda p, q: .008 + .011 * ust(q) + .006 * g(p[:, 0] - .045, .04), on=.004, tl=.0030),
 'geri': dict(T=lambda p, q: .011 + .012 * ust(q) + .014 * ss(.02, -.09, p[:, 0]) * ss(.05, -.04, p[:, 2]), on=.004, ense=-.028, tl=.0032),
 'kivircik': dict(T=lambda p, q: .017 + .010 * ust(q) + .0085 * noise(p * 75), tl=.0),
 'perma': dict(T=lambda p, q: .024 + .012 * ust(q) + .011 * noise(p * 52), tl=0, ense=-.03, yan=-.012),
 'afro': dict(T=lambda p, q: .040 + .014 * ust(q) + .0045 * noise(p * 110), tl=0),
 'ayrik': dict(T=lambda p, q: .008 + .015 * ust(q) * (1 - .85 * g(p[:, 1] - .034, .0055)) + .006 * ss(.03, -.03, p[:, 1]) * ust(q)),
 'daginik': dict(T=lambda p, q: .010 + .013 * ust(q) + .010 * np.maximum(0, noise(p * V(38, 46, 25))) , tl=.0024),
 'kabarik': dict(T=lambda p, q: .005 + .016 * ust(q) + .030 * g(p[:, 0] - .055, .042) * ust(q), tl=.0026),
 'diken': dict(T=lambda p, q: .006 + ust(q) * (.012 + .026 * np.maximum(0, np.sin(p[:, 0] * 175 + 1) * np.sin(p[:, 1] * 165 + 1.5)) ** 1.5), tl=.0008),
 'sampiyon': dict(T=lambda p, q: .0026 + .040 * g(q[:, 1], .017) * ss(.03, .07, p[:, 2] + .12 * np.maximum(0, -p[:, 0])), tl=.0022),
 'asker': dict(T=lambda p, q: .0028 + ust(q) * np.clip(.150 - (p[:, 2]), 0, .03) * .9, tl=.0006),
 'percem': dict(T=lambda p, q: .010 + .010 * ust(q) + .004 * g(p[:, 0] - .08, .03), on=-.030, tl=.0026),
 'dalgali': dict(T=lambda p, q: .015 + .010 * ust(q) + .005 * np.sin(p[:, 0] * 120 + 2.5 * noise(p * 25)), tl=.0022, ense=-.02),
 'tepesi_acik': dict(T=lambda p, q: .010 - .030 * ss(.040, .062, p[:, 2] + .05 * np.maximum(0, p[:, 0])), tl=.0012, ense=-.006),
 'topuz': dict(T=lambda p, q: .0035 + .008 * ss(.045, .07, q[:, 2]), tl=.0024, ek=lambda p, q, d: smin(d, sph(p, (-.075, 0, .118), .026) + .0025 * np.sin(p[:, 2] * 260), .012)),
 'kuyruk': dict(T=lambda p, q: .008 + .005 * ust(q), tl=.0026, on=.004, ek=lambda p, q, d: smin(d, smin(cone(p, (-.100, 0, .062), (-.142, 0, .04), .015, .020), cone(p, (-.142, 0, .04), (-.138, 0, -.105), .021, .006), .015) + .002 * np.sin(p[:, 1] * 330), .012)),
 'jilet': dict(T=lambda p, q: .0028 + .013 * ss(.058, .078, q[:, 2]) - .009 * g(q[:, 2] - .048 + .10 * p[:, 0], .0032) * (p[:, 1] > .03), tl=.0015),
}
def uzun(b, gen, dal=0): # kadın/uzun saç: arkada dökülen hacim
    def ek(p, q, d):
        s = ell(p, (-.052, 0, .0 - b * .5), (.052 + gen, .083 + gen, .075 + b * .62)); s = s + .004 * np.sin(np.arctan2(p[:, 1], -p[:, 0] - .0) * 17 + 2 * noise(p * 22)) + dal * np.sin(p[:, 2] * 95 + noise(p * 20) * 2)
        s = np.maximum(s, -(ell(p, (.03, 0, -.03), (.085, .066, .12)))); s = np.maximum(s, -(cone(p, (-.02, 0, -.03), (-.045, 0, -.25), .058, .066)))
        return smin(d, np.maximum(s, -.075 - b - p[:, 2]), .016)
    return ek
SAC.update({'uzun': dict(T=lambda p, q: .014 + .006 * ust(q), ek=uzun(.09, .0), tl=.0022, lo=(-.19, -.15, 1.36), hd=3600), 'k_uzun': dict(T=lambda p, q: .013 + .006 * ust(q) * (1 - .8 * g(p[:, 1], .005)), ek=uzun(.17, .008), tl=.0022, lo=(-.19, -.15, 1.28), hd=4000),
 'k_dalga': dict(T=lambda p, q: .016 + .008 * ust(q), ek=uzun(.13, .014, .005), tl=.0022, lo=(-.19, -.16, 1.32), hd=4000), 'k_kisa': dict(T=lambda p, q: .015 + .006 * ust(q), on=-.012, ek=uzun(.02, .006), tl=.0022, lo=(-.19, -.15, 1.42), hd=3400),
 'k_topuz': dict(T=lambda p, q: .009 + .005 * ust(q), tl=.0024, ek=lambda p, q, d: smin(d, sph(p, (-.108, 0, .055), .035) + .003 * np.sin(p[:, 1] * 150 + p[:, 2] * 150), .012))})
# ---- sakal ----
def sakal(ad, T, yanak=0, favori=1, cene=1, biy=0, dar=9, alt=0, uz=0, bos=0, tl=.0008, kiv=0):
    def tt(p, q):
        x, y, z = q.T; ustz = np.interp(x, [-.03, .02, .045, .075, .10], [.004, .002, -.024 + yanak, -.044 + yanak * .5, -.044])
        m = ss(-.004, .012, ustz - z) * ss(-.030, -.012, x) * ss(-.012, .006, z - np.interp(x, [-.03, .03, .08], [-.070, -.098, -.126]))
        m = m * (1 - ss(dar - .006, dar + .006, y)); agz = np.sqrt(((y) / .0285) ** 2 + ((z + .0545) / .0148) ** 2); m = m * ss(.92, 1.22, agz)
        if not favori: m = m * ss(.012, .035, x)
        if not cene: m = m * ss(.018, .034, y)
        if bos: m = m * (1 - np.exp(-((y - .031) / .010) ** 2) * (z < -.03) * (x > .04))
        u = np.exp(-((z + .0385) / .0075) ** 2) * (1 - ss(.026, .034, y)) * ss(.06, .075, x)
        return m, np.maximum(m, u * biy)
    def f(P):
        p = P - V(0, 0, HC); q = ay(p); m, m2 = tt(p, q); n = noise(p * 95) * kiv + tel(p, 95, tl) * .8; L = T + uz * ss(-.085, -.125, p[:, 2])
        d = kel(q) - (np.where(m > m2 - 1e-6, L, T * .8) + n) * m2 + .004 * (1 - ss(0, .12, m2)) + .02 * (m2 <= 0)
        if uz: d = smin(d, np.where(m > .3, 1, 1) * (ell(p, (.050, 0, -.112 - uz * .9), (.026 + uz * .2, .040 + uz * .15, .024 + uz * 1.3)) + .003 * noise(p * V(110, 110, 30))), .012)
        return d
    parca(ad, f, (-.05, -.10, 1.40), (.14, .10, 1.66), .0027, 2200, 500, sil=lambda P: (kel(ay(P - V(0, 0, HC))) < -.0009), kafali=True)
SAKAL = {'uc_gun': dict(T=.0022, tl=.0003), 'kisa': dict(T=.0055, biy=1), 'dolgun': dict(T=.0115, biy=1.0, yanak=.006), 'uzun': dict(T=.013, biy=1, yanak=.006, uz=.035), 'dede': dict(T=.014, biy=1, yanak=.008, uz=.075), 'keci': dict(T=.007, dar=.019, favori=0, uz=.012), 'cember': dict(T=.0055, dar=.033, favori=0, biy=1), 'favori': dict(T=.006, cene=0), 'gur_favori': dict(T=.013, cene=0, yanak=.012, biy=1), 'cizgi': dict(T=.0035, yanak=-.045), 'cene': dict(T=.008, dar=.024, favori=0), 'sakalsiz_bag': dict(T=.0050, bos=1, biy=1), 'kivircik': dict(T=.014, biy=1, kiv=.0045, yanak=.006), 'lorr': dict(T=.0065, yanak=-.012, biy=1), 'kaptan': dict(T=.011, biy=0, yanak=-.004)}
# ---- bıyık ----
def zinc(q, pts, rs, k=.004):
    d = None
    for a, b, r1, r2 in zip(pts, pts[1:], rs, rs[1:]): c = cone(q, a, b, r1, r2); d = c if d is None else smin(d, c, k)
    return d
def biyik(ad, pts, rs, ayrik=0):
    def f(P):
        p = P - V(0, 0, HC); q = ay(p); d = zinc(q, pts, rs) + .0009 * np.sin(q[:, 1] * 900 + q[:, 2] * 500 + 2 * noise(p * 60)); return np.maximum(d, ayrik - q[:, 1]) if ayrik else d
    parca(ad, f, (.02, -.09, 1.51), (.14, .09, 1.71), .0019, 1100, 260, kafali=True)
a0 = (.0935, .002, -.0385); BIYIK = {
 'pala': ([a0, (.087, .020, -.0415), (.076, .036, -.052), (.068, .046, -.066)], [.0072, .0074, .0058, .0024]), 'ince': ([a0, (.087, .016, -.042), (.079, .027, -.0475)], [.0028, .0028, .0014]),
 'kalin': ([a0, (.0875, .018, -.040), (.078, .031, -.0475)], [.0080, .0078, .0040]), 'kivrik': ([a0, (.086, .021, -.044), (.076, .038, -.044), (.073, .049, -.033), (.077, .050, -.026)], [.0062, .0060, .0036, .0022, .0014]),
 'kisa': ([a0, (.0895, .013, -.0395)], [.0056, .0048]), 'firca': ([(.0945, .0, -.0365), (.0885, .017, -.0385)], [.0085, .0078]), 'pos': ([(.0935, .002, -.039), (.087, .019, -.042), (.075, .035, -.055), (.071, .037, -.070)], [.0095, .0100, .0080, .0045]),
 'nalpare': ([a0, (.086, .020, -.0415), (.0755, .034, -.052), (.069, .036, -.078), (.066, .033, -.098)], [.0055, .0058, .0056, .0052, .0040]), 'kalem': ([(.092, .004, -.0425), (.084, .022, -.0475)], [.0019, .0012]),
 'uclu': ([a0, (.086, .021, -.043), (.074, .042, -.0445), (.066, .056, -.042)], [.0058, .0050, .0030, .0010]), 'sarkik': ([a0, (.085, .021, -.043), (.0735, .035, -.060), (.066, .036, -.088), (.063, .036, -.112)], [.0055, .0055, .0045, .0034, .0014]),
 'ayrik': ([(.093, .004, -.039), (.0865, .019, -.043), (.077, .032, -.050)], [.0060, .0058, .0024]), 'mahalle': ([a0, (.0865, .019, -.0425), (.0765, .033, -.0515)], [.0060, .0056, .0026]), 'sultan': ([a0, (.085, .024, -.044), (.074, .043, -.040), (.068, .056, -.026), (.070, .059, -.012)], [.0078, .0072, .0050, .0034, .0015]), 'genc': ([(.0925, .003, -.0405), (.086, .017, -.0435)], [.0022, .0014])}
KAS = {'normal': ([(.0905, .013, .0345), (.0835, .031, .0425), (.0645, .0515, .0365)], [.0036, .0040, .0018]), 'kalin': ([(.0905, .011, .0345), (.084, .031, .0425), (.0645, .053, .0365)], [.0056, .0060, .0028]), 'ince': ([(.0895, .014, .036), (.081, .034, .046), (.0635, .052, .037)], [.0020, .0024, .0012]), 'tek': ([(.0945, .0, .0335), (.0905, .013, .0345), (.0835, .031, .0415), (.0645, .0515, .0355)], [.0036, .0046, .0050, .0022]), 'catik': ([(.0915, .011, .0295), (.0835, .031, .0415), (.0645, .0515, .0405)], [.0046, .0050, .0024])}
AV = sys.argv if __name__ == "__main__" else [0, "-", 0, 1]
ne, i, n = AV[1], int(AV[2]), int(AV[3])
IS = [(sac, 's_' + k, v) for k, v in SAC.items()] + [(sakal, 'k_' + k, v) for k, v in SAKAL.items()] + [(biyik, 'b_' + k, dict(pts=v[0], rs=v[1], ayrik=.0022 if k == 'ayrik' else 0)) for k, v in BIYIK.items()] + [(biyik, 'kas_' + k, dict(pts=v[0], rs=v[1])) for k, v in KAS.items()]
if ne != 'hepsi': IS = [x for x in IS if x[1] in ne.split(',')]
for j, (fn, ad, kw) in enumerate(IS):
    if j % n == i: fn(ad, **kw)
if __name__ == "__main__": kaydet(OUT + ('/h_kil%d.npz' % i))
