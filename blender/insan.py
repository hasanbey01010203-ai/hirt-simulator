# HIRT SİMÜLATÖR insan üretici: tek gövde alanı; giysi, saç, sakal hep bu alandan türer.
# X ileri, Y sol, Z yukarı, metre. Kollar 38 derece açık bağlama duruşu.
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, bmesh
from sdf import *
HC = 1.635                                   # kafa merkezi z
D = V(0, .616, -.788); SH = V(-.012, .180, 1.412); EL = SH + D * .285
D2 = V(.10, .60, -.79); D2 = D2 / np.linalg.norm(D2); WR = EL + D2 * .255
NI = V(0, -.796, -.605)                      # avuç içi yönü
HP, KN, AN = V(0, .092, .93), V(.012, .10, .50), V(-.018, .105, .085)
ay = lambda P: P * V(1, 0, 1) + np.abs(P[..., 1:2]) * V(0, 1, 0)      # sol-sağ simetri

def kafa(P):                                 # P kafa merkezine göre, simetrik (y>=0)
    d = ell(P, (-.014, 0, .036), (.097, .0755, .089))
    d = smin(d, ell(P, (.016, 0, -.028), (.069, .060, .080)), .035)
    d = smin(d, cone(P, (-.006, .050, -.050), (.058, .012, -.099), .019, .015), .030)
    d = smin(d, ell(P, (.064, 0, -.100), (.017, .020, .015)), .022)
    d = smin(d, ell(P, (.050, .043, -.004), (.024, .020, .015)), .026)
    d = smin(d, cone(P, (.079, .012, .036), (.060, .050, .034), .009, .008), .020)
    d = smax(d, -ell(P, (.098, .032, .016), (.022, .020, .013)), .016)
    d = smin(d, ell(P, (.066, 0, -.053), (.022, .031, .025)), .018)
    d = smin(d, cone(P, (.079, 0, .032), (.1045, 0, -.013), .0065, .0098), .014)           # burun
    d = smin(d, sph(P, (.1065, 0, -.0165), .0108), .008); d = smin(d, ell(P, (.0935, .0125, -.0205), (.0115, .0072, .0082)), .007)
    d = smax(d, -ell(P, (.0985, .0068, -.0295), (.0065, .0034, .0055)), .003)
    d = smin(d, cone(P, (.0885, .004, -.0475), (.0745, .0262, -.0528), .0050, .0026), .006)  # dudaklar
    d = smin(d, cone(P, (.0868, .003, -.0600), (.0745, .0252, -.0545), .0062, .0028), .006)
    d = smax(d, -ell(P, (.082, 0, -.0536), (.020, .0225, .0009)), .0022)
    d = smin(d, sph(P, (.0655, .0315, .0165), .0158), .007)                                # göz kapağı
    d = smax(d, -ell(P, (.088, .0315, .0160), (.030, .0145, .0054)), .003)
    d = np.maximum(d, -sph(P, (.0655, .0315, .0165), .0130))
    R = rotm('y', .22) @ rotm('z', -.32)
    e = ell(P, (-.012, .0775, .006), (.0165, .0062, .0275), R); e = smax(e, -ell(P, (-.008, .0850, .009), (.0100, .0066, .0190), R), .005)
    e = smin(e, ell(P, (.003, .0745, .002), (.006, .005, .008)), .006)
    return smin(d, e, .007)

def govde(P, kum=0.):                        # kum: kumaş için kas ayrıntısını yumuşat
    k = 1 + kum * 1.2
    d = ell(P, (-.008, 0, 1.275), (.108, .148, .195)); d = smin(d, ell(P, (.004, 0, 1.10), (.098, .139, .16)), .07 * k)
    d = smin(d, ell(P, (-.006, 0, .955), (.102, .147, .105)), .06 * k); d = smin(d, sph(P, (-.052, .070, .905), .082), .05 * k)
    d = smin(d, cone(P, (-.012, .0, 1.425), (-.014, .160, 1.418), .050, .052), .055 * k)
    d = smin(d, ell(P, (.060, .070, 1.335), (.036, .078, .056)), .055 * k)
    d = smin(d, ell(P, (-.075, .075, 1.33), (.04, .065, .09)), .05 * k)
    d = smin(d, cone(P, (-.030, 0, 1.52), (-.022, .125, 1.442), .040, .034), .045)
    d = smin(d, cone(P, (-.024, 0, 1.40), (-.006, 0, 1.56), .057, .0515), .035)
    d = smin(d, cone(P, (.030, .022, 1.445), (-.02, .052, 1.575), .012, .013), .02)           # boyun kası
    if not kum: d = smax(d, -cone(P, (.115, 0, 1.36), (.115, 0, 1.05), .010, .012), .035)
    a = kol(P, k); d = smin(d, a, .032)
    return smin(d, bacak(P, k), .035 * k)
def kol(P, k=1.):
    a = smin(ell(P, SH + D * .03, (.060, .060, .066)), cone(P, SH, EL, .049, .040), .03)
    a = smin(a, ell(P, SH + D * .155 + V(.018, 0, 0), (.036, .040, .072)), .03 * k)
    a = smin(a, cone(P, EL, WR, .0385, .0275), .022); return smin(a, ell(P, EL + D2 * .065 + V(.004, .004, 0), (.044, .040, .075)), .025 * k)
def bacak(P, k=1.):
    b = smin(cone(P, HP, KN, .086, .053), ell(P, (.022, .098, .74), (.072, .075, .17)), .03 * k)
    b = smin(b, ell(P, (.030, .10, .505), (.032, .036, .042)), .025 * k); b = smin(b, cone(P, KN, AN, .050, .033), .025)
    return smin(b, ell(P, (-.036, .104, .36), (.042, .047, .115)), .03 * k)
def ayak(P):
    d = smin(sph(P, (-.045, .106, .040), .036), cone(P, (-.02, .106, .075), (.10, .114, .030), .036, .026), .03)
    d = smin(d, ell(P, (.105, .114, .022), (.055, .044, .020)), .025)
    for i, y in enumerate((.083, .100, .116, .131, .144)): d = smin(d, ell(P, (.158 - i * .008, y, .016), (.017, .0085 - (i > 0) * .001, .013)), .006)
    d = smin(d, cone(P, KN, AN, .050, .033), .03); return smax(d, -P[..., 2] + .001, .006)
def el(P):
    d = cone(P, EL, WR, .0385, .0275); ax = np.stack([V(1, 0, 0), D2, NI]); X, L = V(1, 0, 0), D2
    d = smin(d, rbox(P, WR + L * .052 + X * .002, (.041, .052, .0145), .013, ax), .024)
    d = smin(d, ell(P, WR + L * .035 + X * .028 + NI * .008, (.020, .030, .016)), .012)
    for x, l, r in ((.031, .072, .0092), (.0105, .080, .0095), (-.0095, .074, .0091), (-.0285, .058, .0080)):
        a = WR + L * .098 + X * x; b = a + (L * .92 + NI * .30) * l * .5; c = b + (L * .72 + NI * .68) * l * .5
        d = smin(d, cone(P, a - L * .01, b, r, r * .93), .006); d = smin(d, cone(P, b, c, r * .93, r * .78), .003)
    a = WR + L * .022 + X * .030; b = a + (L * .62 + X * .62 + NI * .35) * .046; c = b + (L * .85 + X * .32 + NI * .35) * .034
    d = smin(d, cone(P, a, b, .0135, .0108), .012); return smin(d, cone(P, b, c, .0108, .0085), .003)
def ten(P): return smin(govde(P), kafa(P - V(0, 0, HC)), .022)

# ---- iskelet ağırlıkları (konumdan, çözümsel) ----
B = 'kalca bel gogus boyun kafa cene kapak kasL kasR agizL agizR kolL dirsekL elL parmakL kolR dirsekR elR parmakR bacakL dizL ayakL bacakR dizR ayakR'.split()
def agirlik(P, kafali=False, elbise=False):
    n = len(P); W = np.zeros((n, len(B)), 'f4'); y = P[:, 1]; z = P[:, 2]; Q = ay(P); sag = y < 0
    b1 = ss(.98, 1.12, z); b2 = ss(1.14, 1.30, z); b3 = ss(1.44, 1.53, z); b4 = ss(1.50, 1.565, z - .25 * P[:, 0] * (z > 1.4))
    if kafali: b3[:] = np.maximum(b3, 0); 
    W[:, 0] = 1 - b1; W[:, 1] = b1 * (1 - b2); W[:, 2] = b2 * (1 - b3); W[:, 3] = b3 * (1 - b4); W[:, 4] = b3 * b4
    def zincir(t, k3):                      # t: gövdeden kola geçiş; k3: (kol, dirsek, el, parmak) payları
        W[:] *= (1 - t)[:, None]
        for j, w in enumerate(k3): 
            for s in (0, 1): W[:, B.index(['kolL', 'dirsekL', 'elL', 'parmakL'][j]) + 4 * s] += np.where(sag == bool(s), t * w, 0)
    q = Q - SH; s = q @ D; rad = ln(q - s[:, None] * D); se = (Q - EL) @ ((D + D2) / 2); sw = (Q - WR) @ D2
    t = ss(-.055, .065, s) * (1 - ss(.115, .165, rad)); t = np.where((z < 1.12) & (Q[:, 1] > .25) | (sw > -.05) & (Q[:, 1] > .3), 1, t)
    e = ss(-.045, .045, se); w = ss(-.03, .025, sw); f = ss(.088, .112, sw) * (((Q - WR)[:, 0]) < .046)
    if not elbise: zincir(t, (1 - e, e * (1 - w), e * w * (1 - f), e * w * f))
    # bacaklar
    zz = z + .25 * (Q[:, 1] - .09); tb = (1 - ss(.80, .985, zz)) * (1 - (t if not elbise else 0)); 
    if elbise: tb = tb * .8
    yan = ss(-.022, .022, y); k = 1 - ss(.445, .555, z); a = (1 - ss(.075, .135, z - .15 * np.clip(P[:, 0], 0, .1)))
    pay = tb * (1 - t if not elbise else 1); W *= (1 - pay)[:, None]
    for s, m in ((0, yan), (3, 1 - yan)):
        i = B.index('bacakL') + s; W[:, i] += pay * m * (1 - k); W[:, i + 1] += pay * m * k * (1 - a); W[:, i + 2] += pay * m * k * a
    if kafali:                              # yüz kemikleri
        p = P - V(0, 0, HC); x, y, z = p.T; Y = np.abs(y); H = W[:, 4].copy(); Z = np.zeros((n, len(B)), 'f4')
        g = lambda c, r: np.exp(-(((p[:, 0] - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2))
        on = ss(-.02, .045, x); dud = 1 - ss(-.0548, -.0522, z); uz = 1 - ss(-.085, -.02, z); kt = 1 - ss(.018, .034, Y); jw = on * (dud * kt * ss(.055, .068, x) + uz * (1 - kt * ss(.055, .068, x))) * ss(-.135, -.105, z)
        Z[:, 5] = jw; mo = g((.074, .026, -.053), (.022, .013, .013)) * .9
        lid = np.exp(-((Y - .0315) / .0165) ** 4) * (x > .055) * ss(.0165, .0200, z) * (1 - ss(.026, .033, z)); Z[:, 6] = lid
        br = g((.072, .032, .040), (.03, .024, .011)) * .95
        for i, m, sg in ((7, br, 1), (8, br, -1), (9, mo, 1), (10, mo, -1)): Z[:, i] = np.where(y * sg >= 0, m, 0)
        tp = Z.sum(1); f = np.minimum(1, 1 / np.maximum(tp, 1e-6)); Z *= f[:, None]; W *= (1 - Z.sum(1) * (H > .5))[:, None]; W += Z * (H > .5)[:, None]
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); w = np.rint(w * 255).astype(int); w[:, 0] += 255 - w.sum(1); return i.astype('u1'), w.astype('u1')

def mesh_simp(P, Q, hedef):                  # Blender ile sadeleştir -> (P, üçgen)
    me = bpy.data.meshes.new('m'); me.from_pydata(P.tolist(), [], Q.tolist()); ob = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); n = len(bm.faces); bm.free()
    if n > hedef:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = hedef / n; d.use_symmetry = False
        dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    else: m2 = me
    v = np.empty(len(m2.vertices) * 3, 'f4'); m2.vertices.foreach_get('co', v); f = np.empty(len(m2.polygons) * 3, 'i4'); m2.polygons.foreach_get('vertices', f)
    bpy.data.objects.remove(ob); return v.reshape(-1, 3), f.reshape(-1, 3)
def ao(f, P, N):
    o = np.zeros(len(P)); w = 0
    for i, h in enumerate((.008, .02, .045, .09)): k = .62 ** i; o += k * np.clip(f(P + N * h) / h, 0, 1); w += k
    return o / w
PARCA = {}
def parca(ad, f, lo, hi, h, hedef, dus=None, renk=None, sil=None, kafali=False, elbise=False, aof=None, duzN=None):
    P, Q = nets(f, lo, hi, h)
    if sil is not None:
        k = ~sil(P); Q = Q[k[Q].all(1)]; u, inv = np.unique(Q, return_inverse=True); P = P[u]; Q = inv.reshape(-1, 4)
    for j, hd in enumerate((hedef, dus) if dus else (hedef,)):
        p, t = mesh_simp(P, Q, hd); N = grad(f, p, h * .5)
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); vn = np.zeros_like(p); [np.add.at(vn, t[:, i], fn) for i in range(3)]; vn /= np.maximum(ln(vn), 1e-12)[:, None]
        kotu = (N * vn).sum(1) < .55; N[kotu] = vn[kotu]
        A = ao(aof or f, p, N); C = renk(p) if renk is not None else np.zeros(len(p)); I, Wt = agirlik(p, kafali, elbise)
        PARCA[ad + ('_d' if j else '')] = dict(p=p, n=N, t=t, a=A, m=np.asarray(C), i=I, w=Wt)
    print(ad, [len(PARCA[k]['t']) for k in (ad, ad + '_d') if k in PARCA], flush=True)
def kaydet(yol):
    np.savez_compressed(yol, **{k + '|' + q: v for k, d in PARCA.items() for q, v in d.items()})
