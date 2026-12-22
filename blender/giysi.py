from insan import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
kmax = lambda *a: np.maximum.reduce(a)
def alan(P):                                 # ortak koordinatlar
    Q = ay(P); q = Q - SH; s = q @ D; r = ln(q - s[:, None] * D); s2 = np.where((Q - EL) @ ((D + D2) / 2) > 0, .285 + (Q - EL) @ D2, s); kolda = (Q[:, 1] > .235) & (Q[:, 2] > .8) & (Q[:, 2] < 1.36 + 0 * s) | (Q[:, 1] > .30)
    return Q, s2, r, kolda
def boyunR(P): c = V(-.017, 0, 0); return np.sqrt((P[:, 0] - (-.022 + (P[:, 2] - 1.42) * .10)) ** 2 * .92 + P[:, 1] ** 2)
def az(P): return np.arctan2(P[:, 1], P[:, 0] + .022)
def kiris(P, s, kolda, g):                   # kumaş kırışıkları: dirsek, bel, koltuk altı
    n = noise(P * V(11, 11, 8)); v = .0030 * n + .0016 * noise(P * 26)
    v = v + np.where(kolda, .0028 * np.sin(s * 118 + 3.2 * noise(P * 9)) * (np.exp(-((s - .285) / .085) ** 2) + .55 * ss(.40, .52, s)), 0)
    v = v + np.where(kolda, 0, .0035 * np.sin(P[:, 2] * 68 + P[:, 1] * 14 + 3 * noise(P * 7)) * np.exp(-((P[:, 2] - 1.03) / .09) ** 2)); return v * g
def ustalan(P, bol, dus):                    # gövde kumaşı + etekte düşüş
    Q = ay(P); d = govde(Q, 1.); d = smin(d, cone(Q, SH + D * .08, EL, .056 + bol, .049 + bol), .02) if bol > .004 else d
    zc = np.clip(P[:, 2], .80, 1.26); e = (np.sqrt((P[:, 0] / (.110 + dus)) ** 2 + (P[:, 1] / (.151 + dus)) ** 2) - 1) * .125
    return np.where(P[:, 2] < 1.40, smin(d, np.maximum(e, np.abs(P[:, 2] - 1.03) - .23), .05), d)
def ust(ad, t, kol, etek, bol=0, dus=0, g=1, yaka=None, on=None, ic=None, yc=.072, ref=None, ek=None, hd=4200, kapson=0, sisme=0):
    """kol: kol boyu (0 askılı), etek: alt sınır z, on: ön açıklık (fonksiyon z->yarı genişlik), yaka: tur"""
    def bolge(P, Q, s, r, kd):
        d = etek - P[:, 2] + .006 * noise(P * 7) * g
        if kol > 0: d = np.maximum(d, np.where(kd, s - kol, -1))
        else: d = kmax(d, .172 - ln((Q - V(-.01, .250, 1.395)) * V(.75, 1, .72)), np.where(Q[:, 1] > .2, 1, -1))
        bz = boyunR(P); a = az(P); alt = 1.462 - .022 * np.cos(a) - (yc - .072) * 1.6 * np.maximum(0, np.cos(a))
        return np.maximum(d, np.minimum(P[:, 2] - alt, yc - bz + .0) if yaka is None else np.where(bz < .118, P[:, 2] - 1.478, -1))
    def f(P):
        Q, s, r, kd = alan(P); kr = kiris(P, s, kd, g); tt = t + kr
        if sisme: ph = np.where(kd, s, P[:, 2]); tt = tt + sisme * np.abs(np.sin(ph * 3.1416 / .062)) ** .6
        base = ustalan(P, bol, dus); d = base - tt
        if yaka is not None: d = smax(d, bolge(P, Q, s, r, kd), .005)
        if yaka == 'dik' or yaka == 'gomlek' or yaka == 'ceket' or yaka == 'kapson':
            R = boyunR(P); a = az(P); A = np.abs(a); h = P[:, 2]; ku = lambda off, kl: np.abs(base - (t + off)) - kl; yk = np.where(R < .19, -1, 1)
            if yaka == 'dik': c = kmax(ku(.004, .0055), h - 1.528 + .012 * np.cos(a), 1.44 - h, yk)
            elif yaka == 'gomlek': c = kmax(ku(.0045, .0048), h - 1.516 + .012 * np.cos(a), 1.470 - .050 * np.exp(-((A - .60) / .34) ** 2) - .010 * np.cos(a) - h, (.17 - A) * .07, yk)
            elif yaka == 'ceket':
                c = kmax(ku(.0065, .0060), h - 1.516 + .016 * np.cos(a), 1.452 - .012 * np.cos(a) - h, (.45 - A) * .08, yk); w = on(h); yy = Q[:, 1] - w; gn = .048 * ss(1.14, 1.36, h) + .004
                c = np.minimum(c, kmax(ku(.0050, .0050), np.abs(yy - gn * .5) - gn * .5, 1.14 - h, h - 1.445, np.where(P[:, 0] > 0, -1, 1)))
            else: c = kmax(ku(.010, .011), h - 1.520 + .030 * np.cos(a), 1.42 - h, yk); c = smin(c, kmax(ell(P, (-.095, 0, 1.415), (.055, .125, .085)), -ell(P, (-.07, 0, 1.48), (.035, .085, .055))), .02)
            d = smin(d, c, .006)
        d = smax(d, bolge(P, Q, s, r, kd), .005) if yaka is None else d
        if on is not None:
            w = on(P[:, 2]); ac = (w - Q[:, 1]) * .8; ac = np.where((P[:, 0] > .0), ac, -1.); icd = -(base + .006); d = np.maximum(d, np.minimum(np.maximum(ac, -1), 1)); d = np.maximum(d, np.where(P[:, 2] < 1.475, icd, -1))
        if ek is not None: d = ek(P, Q, s, kd, d)
        return d
    def sil(P):
        if on is None: return np.zeros(len(P), bool)
        Q, s, r, kd = alan(P); b = ustalan(P, bol, dus); w = on(P[:, 2]); uz = (P[:, 2] - etek > .05) & ~((P[:, 0] > 0) & (Q[:, 1] - w < .07)) & (~kd | (s < kol - .04)) & (P[:, 2] < 1.42)
        return (b < -.0035) & uz
    parca(ad, f, (-.22, -.66, max(.0, etek - .04)), (.23, .66, 1.56), .0068, hd, 1100, renk=ref, sil=sil)
def r_ust(P, kol, etek, yaka=0, manset=0, dugme=None, serit=0, fermuar=0, cep=0, etekb=0):
    Q, s, r, kd = alan(P); m = np.zeros(len(P))
    if serit: m[kd & (np.abs((Q - SH) @ np.cross(D, V(1, 0, 0))) > 0) & (((Q - SH) @ np.cross(V(1, 0, 0), D)) > .030) & (np.abs(Q[:, 0] + .008) < .020)] = 6
    if manset: m[kd & (s > kol - manset)] = 6
    if etekb: m[~kd & (P[:, 2] < etek + etekb)] = 6
    if yaka: m[(boyunR(P) < .115) & (P[:, 2] > 1.462)] = 6
    if fermuar: m[(np.abs(P[:, 1]) < .006) & (P[:, 0] > .03) & (P[:, 2] < 1.52)] = 7
    return m
def dugmeli(zs, x=1): 
    def ek(P, Q, s, kd, d):
        b = np.maximum(np.abs(P[:, 1]) - .014, -P[:, 0]); d = d - .0022 * (1 - ss(-.003, .003, b)) * (P[:, 2] < 1.44)
        for z in zs: k = ln((P[:, 1:] - V(0, z))) ; d = d - .0030 * (1 - ss(.0055, .0085, k)) * (P[:, 0] > 0)
        return d
    return ek
US = {
 'tisort': lambda a: ust(a, .0075, .195, .885, .010, .004, ref=lambda P: r_ust(P, .195, .885)),
 'dar_tisort': lambda a: ust(a, .0045, .165, .915, 0, -.010, .45, ref=lambda P: r_ust(P, .165, .915)),
 'polo': lambda a: ust(a, .0075, .190, .885, .008, .003, yaka='gomlek', ek=dugmeli((1.40, 1.44)), ref=lambda P: r_ust(P, .19, .885, 1, .022)),
 'atlet': lambda a: ust(a, .0045, 0, .905, 0, -.008, .5, yc=.095),
 'gomlek': lambda a: ust(a, .0080, .535, .870, .008, .004, yaka='gomlek', ek=dugmeli((.93, 1.01, 1.09, 1.17, 1.25, 1.33, 1.41)), ref=lambda P: r_ust(P, .535, .87, 0, 0)),
 'gomlek_acik': lambda a: ust(a, .0095, .535, .865, .008, .006, yaka='gomlek', on=lambda z: np.interp(z, [.86, 1.12, 1.20, 1.47], [.022, .004, .012, .068]), ic=.0030, ref=lambda P: r_ust(P, .535, .87)),
 'gomlek_kisa': lambda a: ust(a, .0085, .205, .865, .013, .010, yaka='gomlek', on=lambda z: np.interp(z, [.86, 1.20, 1.29, 1.47], [.001, .001, .008, .048]), ic=.0030, ref=lambda P: r_ust(P, .205, .87)),
 'esofman': lambda a: ust(a, .0125, .530, .885, .008, .002, 1.2, yaka='dik', ref=lambda P: r_ust(P, .53, .885, 1, .035, serit=1, fermuar=1, etekb=.035)),
 'deri_mont': lambda a: ust(a, .0195, .535, .905, .008, .000, .8, yaka='ceket', on=lambda z: np.interp(z, [.9, 1.05, 1.30, 1.47], [.050, .044, .060, .082]), ic=.0115, ref=lambda P: r_ust(P, .535, .9, 0, 0)),
 'sisme': lambda a: ust(a, .022, .530, .895, .010, .004, .6, yaka='dik', on=lambda z: np.interp(z, [.88, 1.2, 1.47], [.035, .035, .060]), ic=.0115, sisme=.013, hd=5200, ref=lambda P: r_ust(P, .53, .9, 0, .02)),
 'kot_ceket': lambda a: ust(a, .0195, .530, .905, .006, .010, .9, yaka='gomlek', on=lambda z: np.interp(z, [.9, 1.2, 1.47], [.040, .040, .066]), ic=.0115, ref=lambda P: r_ust(P, .53, .925, 0, .03, etekb=.035)),
 'ceket': lambda a: ust(a, .0185, .520, .800, .006, .008, .55, yaka='ceket', on=lambda z: np.interp(z, [.80, .98, 1.06, 1.47], [.060, .012, .012, .088]), ic=.0115, ref=lambda P: r_ust(P, .52, .8)),
 'kapson': lambda a: ust(a, .0150, .530, .870, .010, .006, 1.2, yaka='kapson', ref=lambda P: r_ust(P, .53, .87, 0, .035, etekb=.04)),
 'kazak': lambda a: ust(a, .0135, .530, .880, .010, .004, 1, ref=lambda P: r_ust(P, .53, .88, 1, .03, etekb=.035)),
 'yelek': lambda a: ust(a, .0170, 0, .900, 0, .0, .5, yc=.10, on=lambda z: np.interp(z, [.89, .93, 1.22, 1.47], [.022, .006, .006, .090]), ic=.0115),
 'uzun_kol': lambda a: ust(a, .0065, .540, .890, .004, .0, .8, ref=lambda P: r_ust(P, .54, .89)),
}
def bacaklik(ad, t, boy, bol=(0, 0), agiz=0, g=1, ref=None, bel=1.000, h=.0068, hd=3600, salvar=0, kat=1):
    """boy: paça alt z; bol: (diz, bilek) ek yarıçap"""
    def f(P):
        Q = ay(P); d = govde(Q, 1.); z = P[:, 2]
        d = smin(d, cone(Q, HP + V(0, .004, -.02), KN, .094 + bol[0] * .5, .058 + bol[0]), .03); d = smin(d, cone(Q, KN, AN + V(0, 0, -.02), .057 + bol[0], .043 + bol[1]), .02)
        if salvar: d = smin(d, ell(P, (.0, 0, .70), (.12, .165, .22)), .07)
        n = noise(P * V(12, 12, 8)); k = .0028 * n + .0045 * np.sin(z * 92 + 3 * noise(P * 8)) * np.exp(-((z - boy - .04) / .07) ** 2) * kat + .0026 * np.sin(z * 75 + Q[:, 1] * 30 + 3 * noise(P * 9)) * np.exp(-((z - .50) / .07) ** 2) + .0030 * np.sin(z * 60 + Q[:, 1] * 45) * np.exp(-((z - .90) / .04) ** 2)
        d = d - t * (1 - .6 * ss(.89, .95, z)) - k * g * (1 - .7 * ss(.90, .96, z))
        if agiz: d = np.where(z < boy + .045, np.maximum(d, -9) + agiz * ss(boy + .045, boy + .02, z) , d)
        return smax(smax(d, np.maximum(z - bel, np.where(Q[:, 1] > .24, 1, -1)), .004), boy - z + .004 * n, .004)
    parca(ad, f, (-.24, -.27, max(0, boy - .03)), (.24, .27, 1.03), h, hd, 950, renk=ref)
def r_alt(P, serit=0, kemer=0, bel=1.0, cep=0):
    m = np.zeros(len(P)); Q = ay(P)
    if serit: m[(np.abs(P[:, 0] + .004) < .019) & (Q[:, 1] > .12 - (1 - P[:, 2]) * .0)] = 6
    if kemer: m[P[:, 2] > bel - .034] = 6; m[(P[:, 2] > bel - .036) & (P[:, 0] > .05) & (np.abs(P[:, 1]) < .020)] = 7
    return m
def etek(ad, boy, gen, t=.008):
    def f(P):
        z = P[:, 2]; d = govde(ay(P), 1.) - t; u = np.clip((1.0 - z) / .6, 0, 1); a = np.arctan2(P[:, 1], P[:, 0]); r = np.sqrt((P[:, 0] / (.125 + gen * u)) ** 2 + (P[:, 1] / (.163 + gen * .9 * u)) ** 2) - 1 - .035 * u * np.sin(a * 11 + noise(P * 5)); e = r * .14
        return smax(np.maximum(smin(np.where(z > .9, d, 1), e, .03), np.where(np.abs(P[:, 1]) > .32, 1, -1)), np.maximum(z - 1.01, boy - z), .004)
    parca(ad, f, (-.3, -.36, max(0, boy - .03)), (.3, .36, 1.04), .0075, 2800, 700, renk=lambda P: r_alt(P, kemer=1, bel=1.01) * 0, elbise=True)
AL = {
 'dar_kot': lambda a: bacaklik(a, .0062, .085, (-.004, -.006), g=.8, ref=lambda P: r_alt(P, kemer=1)), 'pantolon': lambda a: bacaklik(a, .0085, .050, (.008, .018), g=.7, ref=lambda P: r_alt(P, kemer=1)),
 'bol': lambda a: bacaklik(a, .0110, .038, (.020, .036), g=1.1, ref=lambda P: r_alt(P, kemer=1)), 'esofman': lambda a: bacaklik(a, .0110, .070, (.012, .012), agiz=.014, g=1.3, ref=lambda P: r_alt(P, serit=1)),
 'sort': lambda a: bacaklik(a, .0110, .470, (.028, 0), g=1, ref=lambda P: r_alt(P, serit=1), hd=2400), 'salvar': lambda a: bacaklik(a, .0140, .080, (.030, .004), salvar=1, agiz=.006, g=1.6),
 'kargo': lambda a: bacaklik(a, .0120, .060, (.018, .020), g=1.2, ref=lambda P: r_alt(P, kemer=1)), 'etek_diz': lambda a: etek(a, .52, .035), 'etek_uzun': lambda a: etek(a, .13, .10)}
def taban(P, sivri=0, h0=0, h1=.026, bur=0, gen=0):
    x, y, z = P.T; cx = y - np.interp(x, [-.09, 0, .1, .2], [.106, .107, .114, .112]); w = np.interp(x, [-.085, -.05, 0, .06, .10, .14, .165 + sivri, .19 + sivri], [.012, .032, .034, .043, .046, .041 - bur, .022 - bur, .003]) + gen
    return smax(np.maximum(np.abs(cx) - w, np.maximum(x - .185 - sivri, -.088 - x)), np.maximum(z - h1, h0 - z), .008)
def ayakkabi(ad, boy=.085, t=.007, sivri=0, tb=.026, topuk=0, bur=0, ek=None, ref=None, sis=0, hd=2600):
    def f(P):
        Q = ay(P); d = smin(sph(Q, (-.045, .106, .046), .036), cone(Q, (-.02, .106, .085), (.10, .114, .036), .037, .028), .03); d = smin(d, ell(Q, (.110 + sivri * .5, .114, .030), (.058 + sivri * .6, .043 - bur, .024)), .025)
        d = smin(d, cone(Q, AN + V(0, 0, .2), AN, .042, .040), .03) - t - sis * ss(.04, .09, Q[:, 2]); d = smax(d, Q[:, 2] - boy - .15 * np.maximum(0, -Q[:, 0] - .02) * (boy < .1), .006)
        s = taban(Q, sivri, topuk * 0, tb, bur, .002)
        if topuk: s = np.maximum(s, np.where(Q[:, 0] > -.030, .4 * (topuk - .006 - Q[:, 2]) - .0 + .0 * Q[:, 0], -1) * (Q[:, 0] < .035)); 
        d = np.minimum(np.maximum(d, tb - .004 - Q[:, 2]), s)
        return d if ek is None else ek(Q, d)
    def rk(P):
        m = np.zeros(len(P)); m[P[:, 2] < tb + .001] = 8
        if ref is not None: ref(ay(P), m)
        return m
    parca(ad, f, (-.13, -.21, -.01), (.30, .21, boy + .05), .0044, hd, 520, renk=rk)
def bagcik(Q, d):
    for i in range(4):
        x = .035 + i * .019; z = np.interp(x, [.03, .1], [.088, .068]); d = np.minimum(d, cone(Q, (x, .094, z), (x + .006, .126, z), .0034, .0034))
    return d
def bagr(Q, m): m[(np.abs(Q[:, 1] - .110) < .020) & (Q[:, 0] > .025) & (Q[:, 0] < .105) & (Q[:, 2] > .062)] = 6
def terlik(ad, corap):
    def f(P):
        Q = ay(P); a = (smin(sph(Q, (-.045, .106, .050), .035), smin(cone(Q, (-.02, .106, .085), (.10, .114, .040), .036, .026), ell(Q, (.110, .114, .034), (.055, .042, .021)), .025), .03) if corap else ayak(Q - V(0, 0, .018))) - (.003 if corap else 0)
        a = smin(a, cone(Q, KN, AN, .050, .034) - (.0035 if corap else 0), .03); a = np.maximum(a, Q[:, 2] - (.20 if corap else .125))
        b = np.maximum(ell(Q, (.080, .112, .034), (.060, .054, .046)), np.abs(Q[:, 0] - .080 - .18 * (Q[:, 2] - .04)) - .036); return np.minimum(np.minimum(a, b), taban(Q, 0, 0, .021, 0, .005))
    def rk(P):
        Q = ay(P); m = np.zeros(len(P)) + 6; b = np.maximum(ell(Q, (.080, .112, .034), (.060, .054, .046)), np.abs(Q[:, 0] - .080 - .18 * (Q[:, 2] - .04)) - .036); m[b < .002] = 0; m[taban(Q, 0, 0, .021, 0, .005) < .001] = 8; return m
    parca(ad, f, (-.13, -.21, -.01), (.24, .21, .23), .0044, 2800, 560, renk=rk)
AY = {'spor': lambda a: ayakkabi(a, .088, .0085, tb=.031, ek=bagcik, ref=bagr), 'kundura': lambda a: ayakkabi(a, .080, .0055, .010, .020, topuk=.022, bur=.004), 'sivri': lambda a: ayakkabi(a, .082, .0055, .055, .018, topuk=.026, bur=.014), 'bot': lambda a: ayakkabi(a, .190, .0095, tb=.034, ek=bagcik, sis=.003), 'terlik': lambda a: terlik(a, 0), 'corap_terlik': lambda a: terlik(a, 1), 'babet': lambda a: ayakkabi(a, .050, .0035, 0, .012, bur=.006), 'krampon': lambda a: ayakkabi(a, .080, .0065, .006, .020, ek=bagcik, ref=bagr)}
IS = [('u_' + k, v) for k, v in US.items()] + [('a_' + k, v) for k, v in AL.items()] + [('y_' + k, v) for k, v in AY.items()]
if __name__ == '__main__':
    ne, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if ne != 'hepsi': IS = [x for x in IS if x[0] in ne.split(',')]
    for j, (ad, fn) in enumerate(IS):
        if j % n == i: fn(ad)
    kaydet(OUT + ('/h_giysi%d.npz' % i))
