from giysi import *
from kil import kel
_p, _n = parca, [0]
def parca(*a, **k):
    _n[0] += 1
    if _n[0] % 4 == int(sys.argv[1]): _p(*a, **k)
hp = lambda P: P - V(0, 0, HC)
def kfa(ad, f, lo, hi, h, hd, dus, renk=None): parca(ad, lambda P: f(hp(P), ay(hp(P))), (lo[0], lo[1], lo[2] + HC), (hi[0], hi[1], hi[2] + HC), h, hd, dus, renk=(lambda P: renk(hp(P), ay(hp(P)))) if renk else None, kafali=False)
def sapka(p, q):
    d = np.maximum(kel(q) - .017 - .004 * ss(.09, .15, p[:, 2]), .052 - .10 * np.maximum(0, -p[:, 0]) * 0 - p[:, 2]); x = p[:, 0] - .075; r = np.sqrt((x / .085) ** 2 + (p[:, 1] / .072) ** 2)
    s = kmax((r - 1) * .07, np.abs(p[:, 2] - (.062 - x * .16 - p[:, 1] ** 2 * 3.2)) - .0028, -x); return smin(d, s, .006)
def kasket(p, q):
    d = kmax(ell(p, (-.006, 0, .085), (.120, .098, .044)), .062 - p[:, 2] - .10 * p[:, 0]); d = smin(d, np.maximum(kel(q) - .012, .055 - p[:, 2]), .02); x = p[:, 0] - .078; r = np.sqrt((x / .052) ** 2 + (p[:, 1] / .070) ** 2)
    return smin(d, kmax((r - 1) * .05, np.abs(p[:, 2] - (.066 - x * .45 - p[:, 1] ** 2 * 3)) - .003, -x), .006)
def bere(p, q): return np.maximum(kel(q) - .014 - .010 * ss(.1, .15, p[:, 2]) - .0016 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 44) - .006 * ss(.075, .066, p[:, 2]), .046 - p[:, 2] + .12 * np.minimum(0, p[:, 0] + .02) + .0)
def gozluk(kare):
    def f(p, q):
        y, z = q[:, 1] - .0335, p[:, 2] - .0135; sx = .0865 - (q[:, 1] ** 2) * 5.0; e = np.sqrt((y / .0265) ** 2 + ((z + (0 if kare else .003)) / (.0165 if kare else .0215)) ** 2) - 1 if not kare else (np.abs(y / .0275) ** 5 + np.abs(z / .0170) ** 5) ** .2 - 1
        cam = np.maximum(e * .018, np.abs(p[:, 0] - sx - .004) - .0014); cer = np.maximum(np.abs(e * .018) - .0016, np.abs(p[:, 0] - sx - .004) - .0025); kop = cone(q, (.094, 0, .0215), (.091, .010, .0205), .0017, .0017); sap = cone(q, (.066, .0640, .020), (-.012, .0835, .018), .0020, .0020); s2 = cone(q, (.066, .0640, .020), (.0655, .058, .018), .0025, .0025); return kmax(np.minimum.reduce([cam, cer, kop, sap, s2]), -1 + 0 * z)
    def r(p, q):
        y, z = q[:, 1] - .0335, p[:, 2] - .0135; e = np.sqrt((y / .0265) ** 2 + ((z + .003) / .0215) ** 2) - 1 if not kare else (np.abs(y / .0275) ** 5 + np.abs(z / .0170) ** 5) ** .2 - 1
        return np.where((e < -.05) & (p[:, 0] > .05), 9, 7)
    return f, r
def kulaklik(p, q): return np.minimum(np.minimum(rbox(q, (-.012, .092, .006), (.028, .014, .034), .012), ell(q, (-.012, .108, .006), (.018, .010, .022))), np.maximum(np.abs(np.sqrt((q[:, 1] / .098) ** 2 + ((p[:, 2] - .01) / .145) ** 2) - 1) * .11 - .004, np.maximum(np.abs(p[:, 0] + .012) - .011, -p[:, 2] + .015)))
def basortu(p, q):
    d = kel(q) - .013 - .010 * ss(.0, -.09, p[:, 0]); d = smin(d, np.maximum(ell(p, (-.022, 0, -.115), (.100, .100, .13)), -9), .05) - .0018 * np.sin(p[:, 2] * 85 + p[:, 0] * 60 + 3 * noise(p * 14)); f = np.sqrt(((p[:, 2] + .012) / .096) ** 2 + (p[:, 1] / .066) ** 2) - 1
    return smax(smax(d, -np.maximum(f * .07, .028 - p[:, 0]), .008), -.225 - p[:, 2] + .25 * np.abs(p[:, 0] + .02), .006)
def yuzey(P0, t):                            # noktayı beden yüzeyine oturt
    P = P0.copy()
    for _ in range(8): d = govde(ay(P), 1.) - t; P = P - (d[:, None]) * grad(lambda X: govde(ay(X), 1.), P)
    return P
def boncuk(ad, pts, r, hd, dus, m=0, h=.0022, ek=None, elbise=False):
    lo, hi = pts.min(0) - r * 2.5, pts.max(0) + r * 2.5
    from mathutils.kdtree import KDTree
    def f(P):
        d = np.full(len(P), 9., 'f4')
        for i, c in enumerate(pts): k = np.abs(P - c).max(1) < .03; d[k] = np.minimum(d[k], ln(P[k] - c) - (r[i] if np.ndim(r) else r))
        d = np.where(d > 1, .02, d); return d if ek is None else np.minimum(d, ek(P))
    parca(ad, f, lo, hi, h, hd, dus, renk=lambda P: np.zeros(len(P)) + m)
def boyunyol(n, ox, zf, za=1.452, t=.020):
    a = np.linspace(-np.pi, np.pi, n, endpoint=False); c = .5 + .5 * np.cos(a); P = np.stack([-.02 + .10 * np.cos(a), (.082 + ox * (1 - np.abs(np.cos(a)))) * np.sin(a) * (1 - .45 * c ** 3), za - (za - zf) * c ** 1.6], 1).astype('f4'); return yuzey(P, t)
def esit(P, ad):                             # eşit aralıklı yeniden örnekle
    P = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(ln(np.diff(P, axis=0)))]; n = int(L[-1] / ad); return np.stack([np.interp(np.linspace(0, L[-1], n, endpoint=False), L, P[:, i]) for i in range(3)], 1).astype('f4')
if __name__ == '__main__':
    kfa('x_sapka', sapka, (-.14, -.11, .0), (.19, .11, .17), .0036, 1800, 420); kfa('x_kasket', kasket, (-.15, -.12, .0), (.16, .12, .15), .0036, 1800, 420); kfa('x_bere', bere, (-.15, -.12, -.04), (.13, .12, .18), .0036, 2000, 420, lambda p, q: np.where(p[:, 2] < .072 - .12 * np.minimum(0, p[:, 0] + .02), 6, 0))
    for a, k in (('x_gozluk', 0), ('x_gozluk2', 1)): f, r = gozluk(k); kfa(a, f, (-.03, -.10, -.03), (.11, .10, .05), .0015, 1800, 420, r)
    kfa('x_kulaklik', kulaklik, (-.06, -.13, -.05), (.03, .13, .18), .0036, 1500, 360); kfa('x_basortu', basortu, (-.18, -.15, -.27), (.13, .15, .15), .0044, 3200, 800)
    boncuk('x_zincir', esit(boyunyol(80, .03, 1.375), .0085), .0052, 3200, 500, 7); 
    z = esit(boyunyol(80, .02, 1.33), .0062); u = z[np.argmin(z[:, 2])]; boncuk('x_kolye', z, .0032, 3000, 500, 7, .0017, lambda P: ell(P, (u[0] + .002, 0, u[2] - .016), (.004, .013, .016)))
    n = np.stack([V(1, 0, 0), D2, NI]); C = WR - D2 * .018
    def hlk(P, r, w, kl): q = (P - C) @ n.T; return np.maximum(np.abs(np.sqrt(q[:, 0] ** 2 * .82 + q[:, 2] ** 2) - r) - kl, np.abs(q[:, 1]) - w), q
    def saat(P): d, q = hlk(P, .0305, .0095, .0022); k = np.maximum(ln(np.stack([q[:, 0], q[:, 1]], 1)) - .0195, np.abs(q[:, 2] + .0325) - .0055); return np.minimum(d, k)
    def rs(P): q = (P - C) @ n.T; k = ln(np.stack([q[:, 0], q[:, 1]], 1)); return np.where((q[:, 2] < -.0365) & (k < .0160), 9, np.where((k < .021) & (q[:, 2] < -.025), 7, 0))
    lo, hi = C - .05, C + .05; parca('x_saat', saat, lo, hi, .0016, 1300, 300, renk=rs)
    M = V(1, -1, 1); parca('x_bileklik', lambda P: hlk(P * M, .0318, .0050, .0020)[0], C * M - .05, C * M + .05, .0018, 900, 220, renk=lambda P: np.zeros(len(P)) + 7)
    F = WR + D2 * .115 + V(.0105, 0, 0); parca('x_yuzuk', lambda P: kmax(np.abs(np.sqrt((((P - F) @ V(1, 0, 0))) ** 2 + ((P - F) @ NI) ** 2) - .0112) - .0022, np.abs((P - F) @ D2) - .0035), F - .02, F + .02, .0011, 500, 120, renk=lambda P: np.zeros(len(P)) + 7)
    G = (WR + D2 * .118 + NI * .022) * M; tp = [G + V(.012 * np.cos(a), .010 * np.sin(a) , -.045 - .055 * np.cos(a * 1) * 1) for a in np.linspace(0, 6.28, 27, endpoint=False)]; boncuk('x_tespih', np.array(tp + [G + V(0, 0, -.108 - .012 * i) for i in range(4)], 'f4'), .0056, 2200, 420, 0)
    # çantalar, kravat, papyon, atkı, kemer
    sf = lambda f, k=1.: (lambda P: f(P, ay(P)))
    def bant(P, nrm, o, w, t, k): return kmax(ustalan(P, 0, 0) - t - k, -(ustalan(P, 0, 0) - t + .004), np.abs((P - V(*o)) @ V(*nrm)) - w)
    nr = np.array([0, .80, .60]) ; nr = nr / np.linalg.norm(nr); cz = lambda P: kmax(bant(P, nr, (0, .045, 1.33), .016, .022, .004), np.where(np.abs(P[:, 1]) > .235, 1, -1))
    parca('x_omuz_canta', lambda P: np.minimum(cz(P), rbox(P, (.030, .215, 1.02), (.075, .035, .055), .014)), (-.2, -.25, .93), (.2, .27, 1.56), .0055, 2600, 560, renk=lambda P: np.where((P[:, 1] > .215) & (np.abs(P[:, 0] - .03) < .012) & (P[:, 2] < 1.08), 7, 0))
    parca('x_bel_canta', lambda P: np.minimum(kmax(ustalan(P, 0, 0) - .024, -(ustalan(P, 0, 0) - .014), np.abs(P[:, 2] - 1.0) - .014, np.where(np.abs(P[:, 1]) > .24, 1, -1)), rbox(P, (.148, .02, .995), (.034, .085, .045), .02)), (-.2, -.25, .9), (.22, .25, 1.08), .0052, 2000, 450, renk=lambda P: np.where((np.abs(P[:, 2] - 1.012) < .004) & (P[:, 0] > .17), 7, 0))
    def kravat(P):
        z = P[:, 2]; w = np.interp(z, [1.02, 1.055, 1.42, 1.44, 1.475], [.001, .034, .017, .013, .020]); b = govde(ay(P), 1.) - .0165; return kmax(b - .0055, -b - .001, np.abs(P[:, 1]) - w, np.where(P[:, 0] > 0, -1, 1), z - 1.48)
    parca('x_kravat', kravat, (0, -.06, 1.0), (.2, .06, 1.5), .0036, 1200, 300)
    parca('x_papyon', lambda P: np.minimum(kmax(ell(ay(P), (.062, .026, 1.468), (.012, .030, .021)), (np.abs(P[:, 2] - 1.468) - .006 - .5 * np.abs(P[:, 1]))), sph(P, (.066, 0, 1.468), .0085)), (.03, -.07, 1.43), (.1, .07, 1.5), .0022, 800, 200)
    def atki(P): R = boyunR(P); a = az(P); h = P[:, 2] - 1.475 + .012 * np.cos(a); d = np.sqrt(((R - .088) / .024) ** 2 + (h / .034) ** 2) - 1; d = d * .024 - .0022 * np.sin(h * 210 + a * 3); b = govde(ay(P), 1.) - .026; k = kmax(b - .012, -b, np.abs(P[:, 1] - .045) - .036, 1.10 - P[:, 2], P[:, 2] - 1.47, np.where(P[:, 0] > 0, -1, 1)); return smin(d, k, .012)
    parca('x_atki', atki, (-.16, -.15, 1.07), (.2, .15, 1.55), .0055, 2600, 560, renk=lambda P: np.where(np.sin(P[:, 2] * 105) > .55, 6, 0) * (P[:, 2] < 1.43))
    kaydet(OUT + '/h_aks%s.npz' % sys.argv[1])
