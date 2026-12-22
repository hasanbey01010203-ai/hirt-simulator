# Hırt Simülatör — mahalle arabaları (kurgusal modeller) (bpy, başsız). X ileri, Y sol, Z yukarı; metre. Orijin: iki aks ortası, yerde.
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mathutils.bvhtree import BVHTree

reset()
M = std_mats()
M['plate'] = mat('plate', '#f4f4f0', 0, 0.5)
M['lens'] = mat('lens', '#20242a', 0.6, 0.12)
M['calip'] = mat('caliper', '#c4281e', 0.2, 0.4)
M['disc'] = mat('disc', '#8d8a86', 0.85, 0.32)
M['ic'] = mat('ic', '#3a3029', 0, .8); M['koltuk'] = mat('koltuk', '#5c4636', 0, .85); M['gosterge'] = mat('gosterge', '#ffd9a0', 0, .4, emit='#ffc070', emit_k=1.0)
M['carbon'] = mat('carbon', '#1c1d20', 0.4, 0.35)


def prof(P, x):
    if x <= P[0][0]: return P[0][1]
    for (a, b), (c, d) in zip(P, P[1:]):
        if x <= c: return b + (d - b) * (x - a) / max(1e-6, c - a)
    return P[-1][1]


def sprof(P, x, s):
    # yumuşatılmış profil: komşuluk ortalaması
    if s <= 0: return prof(P, x)
    w = 0; t = 0
    for k in range(-6, 7):
        g = math.exp(-(k / 3.2) ** 2); w += g; t += g * prof(P, x + k / 6 * s)
    return t / w


class Car:
    def __init__(s, v): s.v = v; s.parts = []

    def body(s):
        v = s.v; Lf, Lr, W, zb = v['Lf'], v['Lr'], v['W'], v['zb']
        N = 84; secs = []
        for i in range(N + 1):
            u = i / N; uu = 0.5 - 0.5 * math.cos(math.pi * u); uu = 0.45 * u + 0.55 * uu
            x = -Lr + (Lf + Lr) * uu
            d = min(Lf - x, x + Lr); rf = v['rn'] if x > 0 else v['rt']
            k = 1.0
            if d < rf: q = 1 - d / rf; k = 1 - (1 - math.sqrt(max(0, 1 - q * q))) * (v['nk'] if x > 0 else v['tk'])
            hw = W / 2 * sprof(v['plan'], x, 0.2) * k
            zt = sprof(v['top'], x, v['sm'])
            z0 = zb + sprof(v['sill'], x, 0.1)
            if d < 0.10: zt -= (1 - math.sqrt(max(0, 1 - (1 - d / 0.10) ** 2))) * 0.055
            rc = min(v['rc'], (zt - z0) * 0.4); h = zt - z0 - rc; cr = v['crown']
            half = [(0, z0), (.55 * hw, z0), (.9 * hw, z0), (.965 * hw, z0 + .045), (.985 * hw, z0 + .3 * h), (1.0 * hw, z0 + v['waist'] * h - .012), (1.0 * hw, z0 + v['waist'] * h + .012), (.978 * hw, z0 + .85 * h), (.965 * hw, z0 + h)]
            ry = rc * 1.35
            for j in range(1, 5):
                a = j / 4 * math.pi / 2
                half.append((.965 * hw - ry * (1 - math.cos(a)), z0 + h + (rc - cr) * math.sin(a)))
            half += [(.55 * hw, zt - cr * .4), (.25 * hw, zt - cr * .08), (0, zt)]
            fb = v.get('fb', .03) * (math.exp(-((x - v['wb'] / 2) / .38) ** 2) + math.exp(-((x + v['wb'] / 2) / .42) ** 2) * .8)
            half = [(y, z + (fb * max(0, min(1, (y / max(hw, .01) - .45) / .4)) if z > z0 + .8 * h else 0)) for y, z in half]
            ring = half + [(-y, z) for y, z in half[-2:0:-1]]
            # burun ve kuyruk eğimi yüksekliğe bağlı kayar
            out = []
            for y, z in ring:
                kf = max(0, (x - (Lf - .55)) / .55); kr = max(0, (-(x) - (Lr - .55)) / .55)
                dx = kf * prof(v['nose'], z) - kr * prof(v['tail'], z)
                out.append((x + dx, y, z))
            secs.append(out)
        ob = loft('body', secs, M['paint']); sharp_auto(ob, v.get('sharp', 28))
        # tekerlek yuvaları
        ob.data.materials.append(M['dark'])
        for sx in (1, -1):
            r = v['r'] + v['gap']; ax = sx * v['wb'] / 2
            for sy in (1, -1):
                c = cyl('cut', r, r, .7, 44, M['dark'], loc=(ax, sy * (W / 2 - .36 + .35), v['r']), rot=(math.pi / 2, 0, 0))
                boolean(ob, c)
        for p in ob.data.polygons:
            c = p.center
            for sx in (1, -1):
                dx, dz = c.x - sx * v['wb'] / 2, c.z - v['r']; rr = math.hypot(dx, dz)
                if rr < v['r'] + v['gap'] + .004 and abs(c.y) > W / 2 - .37 and (abs(p.normal.y) > .98 and abs(c.y) < W / 2 - .3 or rr > v['r'] + v['gap'] - .03 and p.normal.y ** 2 < .1): p.material_index = 1
            if c.z < zb + .02 and p.normal.z < -.8: p.material_index = 1
        sharp_auto(ob, 28)
        s.b = ob; s.parts.append(ob); s.bvhs = [s.tree(ob)]

    def tree(s, ob):
        bm = bmesh.new(); bm.from_mesh(ob.data); t = BVHTree.FromBMesh(bm); bm.free(); return t

    def cabin(s):
        v = s.v; c = v['cab']; n = 72; W2 = v['W'] / 2
        def outline(xf, xr, hw, e, bow):
            P = []
            for k in range(n):
                a = 2 * math.pi * (k + .5) / n; ca, sa = math.cos(a), math.sin(a)
                px = math.copysign(abs(ca) ** (2 / e), ca); py = math.copysign(abs(sa) ** (2 / e), sa)
                x = (xf + xr) / 2 + (xf - xr) / 2 * px - bow * max(0, px) * py * py + bow * .6 * max(0, -px) * py * py
                P.append((x, hw * py, px, py))
            return P
        B = outline(c['ws'], c['rb'], c['hb'] * W2, 7, .2); R = outline(c['rf'], c['rr'], c['ht'] * W2, 6, .1)
        lv = [0, .05, .2, .4, .6, .78, .9, .97, 1.0]; bm = bmesh.new(); rings = []
        for t in lv:
            ring = []
            for b, r in zip(B, R):
                zb = sprof(v['top'], b[0], v['sm']) - .05 - .02 * abs(b[3]); zr = c['z'] - .035 * abs(r[3]) ** 3 - c.get('rd', .02) * (1 - r[2]) / 2 - .012 * (r[2] > .5)
                bul = math.sin(math.pi * t) * c.get('bul', .025)
                tt = t if t < .9 else .9 + (t - .9) * .5
                x = b[0] + (r[0] - b[0]) * tt; y = b[1] + (r[1] - b[1]) * tt
                z = zb + (zr - zb) * (math.sin(min(1, t) * math.pi / 2) * .12 + t * .88)
                m = math.hypot(x - (c['rf'] + c['rr']) / 2, y) or 1
                ring.append(bm.verts.new((x + bul * b[2], y + bul * b[3] * .8, z)))
            rings.append(ring)
        idx = {'paint': 0, 'glass': 1, 'trim': 2}
        for i in range(len(rings) - 1):
            for k in range(n):
                j = (k + 1) % n; f = bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
                px = (B[k][2] + B[j][2]) / 2; py = (B[k][3] + B[j][3]) / 2; mt = 'glass'
                if abs(px) > c.get('pil', .86) and abs(py) > .84: mt = 'paint'
                if abs(py) > .9 and c.get('bp') is not None and abs(px - c['bp']) < c.get('bw', .07): mt = c.get('bm', 'trim')
                if any(abs(py) > .9 and abs(px - q) < .035 for q in c.get('bps', ())): mt = 'paint'
                if abs(py) > .9 and px < c.get('cq', -2): mt = 'paint'
                if px < -.85 and c.get('norear'): mt = 'paint'
                if lv[i] >= .9: mt = 'paint'
                if lv[i] < .05: mt = 'trim'
                f.material_index = idx[mt]
        prev = rings[-1]; cx = (c['rf'] + c['rr']) / 2
        for q, up in ((.8, .012), (.5, .024), (.2, .03)):
            ring = [bm.verts.new((cx + (p.co.x - cx) * q, p.co.y * q, p.co.z + up)) for p in rings[-1]]
            for k in range(n):
                f = bm.faces.new((prev[k], prev[(k + 1) % n], ring[(k + 1) % n], ring[k])); f.material_index = 2 if c.get('groof') else 0
                if c.get('groof'): f.material_index = 1
            prev = ring
        bm.faces.new(prev).material_index = 1 if c.get('groof') else 0
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = obj_from_bm(bm, 'cabin'); [ob.data.materials.append(M[k]) for k in ('paint', 'glass', 'trim')]
        sharp_auto(ob, 40); s.parts.append(ob); s.bvhs.append(s.tree(ob))

    def hit(s, axis, a, b, sg):
        best = None
        for t in s.bvhs:
            if axis == 'x': o, d = Vector((sg * 5, a, b)), Vector((-sg, 0, 0))
            elif axis == 'y': o, d = Vector((a, sg * 3, b)), Vector((0, -sg, 0))
            else: o, d = Vector((a, b, 4)), Vector((0, 0, -1))
            p, nn, i, ds = t.ray_cast(o, d)
            if p and (best is None or ds < best[1]): best = ((p, nn), ds)
        return best[0] if best else None

    # yüzeye oturan parça: outline (düzlemde) merkezden halkalarla örülür, gövdeye ışınla yapıştırılır
    def decal(s, axis, sg, P, m, off=.006, mir=False, nr=4, sub=5):
        Q = []
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]
            for k in range(sub): Q.append((p[0] + (q[0] - p[0]) * k / sub, p[1] + (q[1] - p[1]) * k / sub))
        cx = sum(p[0] for p in Q) / len(Q); cy = sum(p[1] for p in Q) / len(Q)
        for side in ((1, -1) if mir else (1,)):
            bm = bmesh.new(); rings = []
            def V(a, b):
                if axis == 'y': h = s.hit('y', a, b, sg * side)
                else: h = s.hit(axis, a * (side if axis == 'x' else 1), b * (side if axis == 'z' else 1), sg)
                if not h: return None
                p, nn = h
                D = Vector((sg, 0, 0)) if axis == 'x' else Vector((0, sg * side, 0)) if axis == 'y' else Vector((0, 0, 1))
                return bm.verts.new(p + D * off)
            for j in range(nr + 1):
                q = j / nr
                rings.append([V(cx + (p[0] - cx) * q, cy + (p[1] - cy) * q) for p in Q] if j else [V(cx, cy)])
            nq = len(Q)
            for j in range(nr):
                for k in range(nq):
                    f = [rings[j][k], rings[j][(k + 1) % nq], rings[j + 1][(k + 1) % nq], rings[j + 1][k]] if j else [rings[0][0], rings[1][(k + 1) % nq], rings[1][k]]
                    if None in f: continue
                    xs = [p.co for p in f]
                    if max((a - b).length for a in xs for b in xs) > .55: continue
                    try: bm.faces.new(f)
                    except ValueError: pass
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for f in bm.faces:
                f.normal_update(); n = f.normal
                w = n.x * sg if axis == 'x' else n.y * sg * side if axis == 'y' else n.z
                if w < 0: f.normal_flip()
            ob = obj_from_bm(bm, 'dc', m); sharp_auto(ob, 50); s.parts.append(ob)

    def line(s, axis, sg, pts, w=.007, m=None, mir=False, off=.007):
        # panel çizgisi: ince şerit
        seg = []
        for (a, b), (c, d) in zip(pts, pts[1:]):   # uzun çizgi kısa parçalara bölünür, yoksa yelpaze üçgenleri yüzeye gömülür
            n = max(1, math.ceil(math.hypot(c - a, d - b) / .16))
            seg += [((a + (c - a) * k / n, b + (d - b) * k / n), (a + (c - a) * (k + 1) / n, b + (d - b) * (k + 1) / n)) for k in range(n)]
        for (a, b), (c, d) in seg:
            L = math.hypot(c - a, d - b) or 1; nx, ny = -(d - b) / L * w / 2, (c - a) / L * w / 2
            s.decal(axis, sg, [(a + nx, b + ny), (c + nx, d + ny), (c - nx, d - ny), (a - nx, b - ny)], m or M['dark'], off, mir, nr=1, sub=2)

    def flares(s):
        v = s.v; fw = v['fl']; r = v['r'] + v['gap']
        for sx in (1, -1):
            f2 = fw * (1.0 if sx < 0 else v.get('ff', .7))
            for sy in (1, -1):
                S = []
                for i in range(33):
                    a = math.radians(-14 + 208 * i / 32); ca, sa = math.cos(a), math.sin(a)
                    fd = min(1, min(i, 32 - i) / 6 + .25)
                    ys = []
                    for e in (.035, .11):
                        h = s.hit('y', sx * v['wb'] / 2 + (r + e) * ca, max(v['zb'] + .06, v['r'] + (r + e) * sa), sy)
                        ys.append(abs(h[0].y) if h else v['W'] / 2 * .97)
                    y = max(ys); P = []
                    for rr, yy in ((r - .012, y - .05), (r - .012, y + f2 * fd), (r + .012, y + f2 * fd + .004), (r + .045, y + f2 * fd * .8), (r + .1, ys[1] + .004), (r + .1, ys[1] - .02)):
                        P.append((sx * v['wb'] / 2 + rr * ca, sy * yy, max(v['zb'] - .01, v['r'] + rr * sa)))
                    S.append(P)
                ob = loft('fl', S, M['trim' if v.get('blkfl') else 'paint'], True); sharp_auto(ob, 40); s.parts.append(ob)

    def add(s, *o): s.parts += [x for x in o if x]

    def rect(s, cx, cz, w, h, sk=0): return [(cx - w / 2 - sk, cz - h / 2), (cx + w / 2 - sk, cz - h / 2), (cx + w / 2 + sk, cz + h / 2), (cx - w / 2 + sk, cz + h / 2)]

    def oval(s, cx, cz, rx, rz, n=16): return [(cx + rx * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]

    def common(s):
        v = s.v; c = v['cab']; W2 = v['W'] / 2; zb = v['zb']
        # kapı çizgileri
        x0, x1 = v['door']; zt = min(prof(v['top'], x0), prof(v['top'], x1)) - .07
        s.line('y', 1, [(x0 + .02, zt), (x0, zb + .16), (x1 + .05, zb + .16), (x1, zt)], mir=True)
        if v.get('door2'):
            q = v['door2']; s.line('y', 1, [(x1, zb + .16), (q + .12, zb + .16), (q, zb + .42), (q + .02, zt)], mir=True)
            s.decal('y', 1, s.rect(q + .2, zt - .07, .15, .024), M['trim'], .014, True, 1, 2)
        s.decal('y', 1, s.rect(x1 + .16, zt - .07, .15, .024), M['trim'], .014, True, 1, 2)
        # kaput ve bagaj çizgileri
        hx = c['ws'] + .05; hy = W2 * .74
        if not v.get('mid'): s.line('z', 1, [(hx, hy), (v['Lf'] - .32, hy * .9)], mir=True)
        s.line('z', 1, [(c['rb'] - .05, hy * .94), (-v['Lr'] + .16, hy * .9)], mir=True)
        # aynalar
        for sy in (1, -1):
            zx = prof(v['top'], c['ws'] - .2) + .07; mx = c['ws'] - .28
            m = sphere('mir', .1, loc=(mx, sy * (W2 * .97 + .09), zx), scale=(.62, 1.0, .62), seg=14, rings=8, material=M['paint'])
            s.add(m, box('mst', mx + .01, sy * (W2 * .93), zx - .035, .05, .16, .025, M['trim']), box('mgl', mx - .058, sy * (W2 * .97 + .09), zx, .012, .13, .075, M['chrome'], bev=.01))
        # etek + tampon altı
        for sy in (1, -1): s.add(box('sk', 0, sy * (W2 * .95 + .012), zb + .02, v['wb'] - 2 * v['r'] - .2, .07, .05, M['trim'], bev=.012))
        s.add(box('spl', v['Lf'] - .16 + prof(v['nose'], zb), 0, zb + .0, .3, v['W'] * .62, .022, M['trim'], bev=.006))
        for k in range(5 if v.get('dif', 1) else 0): s.add(box('dif', -v['Lr'] + .2 - prof(v['tail'], zb), (k - 2) * .2, zb + .035, .36, .014, .11, M['trim']))
        # plakalar (dokuyu oyun basar)
        for sg, nm in ((1, 'nose'), (-1, 'tail')):
            h = s.hit('x', 0, v['pz'][0 if sg > 0 else 1], sg)
            if h: s.add(box('pl', h[0].x + sg * .012, 0, v['pz'][0 if sg > 0 else 1], .012, .5, .11, M['plate']))
        for y, z in v['ex']:
            h = s.hit('x', y, max(z, zb + .05), -1); hx2 = (h[0].x if h else -v['Lr']) + .05
            t = lathe('ext', [(hx2 + .18, .043), (hx2 - .1, .045), (hx2 - .105, .040), (hx2 - .1, .036), (hx2 + .1, .035)], 18, M['chrome']); move(t, 0, y, z); s.add(t)
        for y, z in v['ex']: s.add(cyl('exi', .034, .034, .02, 14, M['dark'], loc=(-v['Lr'] + .02 - prof(v['tail'], zb), y, z), rot=(0, math.pi / 2, 0)))

    def finish(s):
        v = s.v; ob = join(s.parts, 'dc_' + v['id']); return ob


def ic(c):
    # kabin boşluğu + koltuk, torpido, direksiyon
    v = c.v; q = v['cab']; W2 = v['W'] / 2; x1, x0 = q['ws'] + .02, max(q['rb'] + .16, -v['Lr'] + .25); w = W2 * .84
    cut = box('kes', (x1 + x0) / 2, 0, .30 + .5, x1 - x0, 2 * w, 1.0, M['ic']); n0 = len(c.b.data.materials); c.b.data.materials.append(M['ic']); boolean(c.b, cut)
    for p in c.b.data.polygons:
        g = p.center
        if x0 - .01 < g.x < x1 + .01 and abs(g.y) < w + .008 and (abs(abs(g.y) - w) < .008 or abs(g.x - x0) < .008 or abs(g.x - x1) < .008 or abs(g.z - .30) < .008): p.material_index = n0
    zt = prof(v['top'], q['ws']); sx = q['rf'] - .30 if v.get('ks') is None else v['ks']
    def koltuk(x, y, w, k=0):
        a = box('k1', x + .22, y, .47, .50, w, .17, M['koltuk'], bev=.05); b = box('k2', x - .06, y, .76, .15, w, .56, M['koltuk'], bev=.055); xform(b, Matrix.Translation((x - .06, y, .5)) @ Matrix.Rotation(-.22, 4, 'Y') @ Matrix.Translation((-x + .06, -y, -.5))); c.add(a, b)
        if k: c.add(box('k3', x - .20, y, 1.13, .09, .24, .15, M['koltuk'], bev=.035))
    for sy in (1, -1): koltuk(sx, sy * W2 * .44, W2 * .60, 1)
    for i in range(v.get('sira', 1)):
        xr = sx - .82 - i * .78
        if xr > x0 + .10: koltuk(xr, 0, W2 * 1.45)
    tp = extrude_xz([(x1 - .02, .42), (x1 - .02, zt + .0), (x1 - .16, zt + .005), (x1 - .36, zt - .03), (x1 - .38, zt - .13), (x1 - .26, zt - .22), (x1 - .24, .42)], -w + .01, w - .01, 'tp', M['ic']); bevel(tp, .015, 2, 30)
    gs = box('gs', x1 - .378, W2 * .44, zt - .075, .02, .34, .10, M['dark'], bev=.01); g2 = [cyl('gg', .036, .036, .012, 18, M['gosterge'], loc=(x1 - .391, W2 * .44 + dy, zt - .075), rot=(0, math.pi / 2, 0)) for dy in (-.08, .08)]
    c.add(tp, gs, *g2, box('tyb', x1 - .384, 0, zt - .10, .015, .19, .07, M['dark']), box('trd', x1 - .392, 0, zt - .10, .006, .12, .02, M['gosterge']), box('vts', x1 - .60, 0, .42, .7, .16, .12, M['ic'], bev=.02), cyl('vt', .011, .009, .24, 8, M['chrome'], loc=(x1 - .62, 0, .56), rot=(0, -.2, 0)), sphere('vtt', .027, loc=(x1 - .645, 0, .69), seg=12, rings=8, material=M['dark']))
    d = [cyl('dk', .02, .02, .22, 8, M['dark'], loc=(x1 - .47, W2 * .44, zt - .10), rot=(0, math.pi / 2 - .35, 0))]
    n = 28; R = .185; S = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n; S.append([((R + .014 * math.cos(b)) * math.sin(a) * -math.sin(.42) + .014 * math.sin(b) * math.cos(.42), (R + .014 * math.cos(b)) * math.cos(a), (R + .014 * math.cos(b)) * math.sin(a) * math.cos(.42) + .014 * math.sin(b) * math.sin(.42)) for b in [2 * math.pi * k / 8 for k in range(8)]])
    r = loft('dir', S, M['dark'], False); hub = [sphere('h', .045, scale=(.5, 1, 1), seg=12, rings=8, material=M['dark'])]
    for a in (0.2, math.pi - .2, -math.pi / 2): hub.append(cyl('kl', .010, .010, .17, 6, M['chrome'], loc=(-.09 * math.sin(a) * math.sin(.42), .09 * math.cos(a), .09 * math.sin(a) * math.cos(.42)), rot=(0, 0, 0)))
    for h, a in zip(hub[1:], (0.2, math.pi - .2, -math.pi / 2)): 
        h.data.transform(Matrix.Translation(-Vector((-.09 * math.sin(a) * math.sin(.42), .09 * math.cos(a), .09 * math.sin(a) * math.cos(.42))))); dv = Vector((-math.sin(a) * math.sin(.42), math.cos(a), math.sin(a) * math.cos(.42))); h.data.transform(Matrix.Translation(dv * .09) @ dv.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    st = join([r] + hub, 'st'); st.data.transform(Matrix.Translation((x1 - .57, W2 * .44, zt - .055))); c.add(st, *d)
    c.add(sphere('ay', .06, loc=(q['rf'] + .10, 0, q['z'] - .13), scale=(.25, 1.6, .5), seg=12, rings=6, material=M['dark']))
    v['otur'] = [round(sx + .10, 3), round(W2 * .44, 3), .56]; v['dirk'] = [round(x1 - .57, 3), round(W2 * .44, 3), round(zt - .055, 3)]


def lamp(c, sg, P, inner, mir=True, m='head'):
    c.decal('x', sg, P, M['lens'], .008, mir, 3, 4)
    for q in inner: c.decal('x', sg, q, M[m], .016, mir, 2, 3)


base = dict(zb=.14, r=.32, gap=.055, sm=.12, rc=.09, crown=.03, waist=.62, rn=.42, rt=.34, nk=.42, tk=.3, fl=.05, sharp=28,
            sill=[(-3, .08), (-1.9, .06), (-1.6, 0), (1.6, 0), (1.95, .02), (3, .05)], plan=[(-3, .96), (-1.2, 1), (1.0, 1), (3, .95)],
            nose=[(.1, .02), (.35, .04), (.6, .0), (.9, -.05)], tail=[(.1, -.06), (.4, .03), (.7, .02), (1.0, -.03)], pz=(.36, .62), ex=[(.42, .2), (.54, .2)])


def V(id, **k): d = dict(base); d.update(k); d['id'] = id; return d



def tampon(c, m='chrome', h=.10, dz=0):
    v = c.v
    for sg, L in ((1, v['Lf']), (-1, v['Lr'])):
        W = v['W']; P = []
        for i in range(15):
            y = -W / 2 * 1.0 + W * i / 14; b = max(0, abs(y) - W / 2 * .80) / (W / 2 * .2); P.append((sg * (L + .075 - .15 * b ** 2), y))
        S = [[(x - sg * .03, y, .44 + dz - h / 2), (x + sg * .02, y, .44 + dz - h / 2), (x + sg * .045, y, .44 + dz - h * .2), (x + sg * .045, y, .44 + dz + h * .2), (x + sg * .02, y, .44 + dz + h / 2), (x - sg * .03, y, .44 + dz + h / 2)] for x, y in P]
        o = loft('tmp', S, M[m]); sharp_auto(o, 35); c.add(o)
        for y in (.36, -.36): c.add(box('tl', sg * (L + .118), y, .44 + dz, .03, .05, h * 1.5, M['trim'], bev=.008))
def izgara(c, z, w, h, n=6, dik=False):
    c.decal('x', 1, c.rect(0, z, w, h), M['dark'], .008, False, 2, 8)
    if dik:
        for k in range(n * 3): c.decal('x', 1, c.rect(-w / 2 + w * (k + .5) / (n * 3), z, .010, h * .9), M['chrome'], .016, False, 1, 2)
    else:
        for k in range(n): c.decal('x', 1, c.rect(0, z - h / 2 + h * (k + .5) / n, w * .98, .008), M['chrome'], .016, False, 1, 8)
    for q in (c.rect(0, z + h / 2, w + .02, .014), c.rect(0, z - h / 2, w + .02, .014)): c.decal('x', 1, q, M['chrome'], .020, False, 1, 8)
def yuvarlak(c, ys, z, r=.082):
    for y in ys: c.decal('x', 1, c.oval(y, z, r * 1.12, r * 1.12), M['chrome'], .014, True, 2, 1); c.decal('x', 1, c.oval(y, z, r * .94, r * .94), M['head'], .024, True, 2, 1)
def kare(c, y, z, w, h): c.decal('x', 1, c.rect(y, z, w + .025, h + .025), M['chrome'], .012, True, 2, 4); c.decal('x', 1, c.rect(y, z, w, h), M['head'], .022, True, 2, 4); c.decal('x', 1, c.rect(y + w / 2 + .045, z, .06, h), M['amber'], .018, True, 1, 3)
def stop(c, y, z, w, h, bol=3):
    c.decal('x', -1, c.rect(y, z, w + .02, h + .02), M['chrome'], .008, True, 2, 4)
    for k in range(bol): c.decal('x', -1, c.rect(y - w / 2 + w * (k + .5) / bol, z, w / bol - .012, h), M['amber' if k == bol - 1 and bol > 2 else 'tail' if k < bol - 1 or bol < 3 else 'tail'], .016, True, 1, 3)
def serit(c, z, w=.02, m='chrome'): L = c.v; c.line('y', 1, [(-L['Lr'] + .12, z), (L['Lf'] - .12, z)], w=w, m=M[m], mir=True, off=.010)
SED = dict(dif=0, zb=.17, r=.295, rc=.055, crown=.022, sm=.06, rn=.17, rt=.15, nk=.16, tk=.13, fl=.018, waist=.68, sharp=24, nose=[(.1, -.02), (.3, .03), (.5, .0), (.85, .03)], tail=[(.1, -.02), (.45, .03), (.6, 0), (1, -.02)], pz=(.34, .56), ex=[(.45, .2)])
def Y(id, **k): d = dict(SED); d.update(k); return V(id, **d)
def bit(c): c.common(); ic(c); return c
def poyraz():
    c = Car(Y('poyraz', wb=2.42, Lf=2.00, Lr=2.02, W=1.62, top=[(-2.02, .90), (-1.36, .95), (.76, .92), (2.0, .85)], cab=dict(ws=.88, rf=.30, rr=-.80, rb=-1.30, hb=.93, ht=.78, z=1.40, bp=-.12, cq=-.86, pil=.85, bul=.014, rd=.0), door=(.74, -.14), door2=-1.02))
    c.body(); c.cabin(); c.flares(); izgara(c, .695, .86, .15, 6); kare(c, .60, .695, .19, .13); tampon(c); stop(c, .56, .74, .36, .15); serit(c, .60); return bit(c)
def simsek():
    c = Car(Y('simsek', wb=2.42, Lf=2.04, Lr=2.04, W=1.62, top=[(-2.04, .92), (-1.4, .955), (.76, .925), (2.04, .84)], cab=dict(ws=.88, rf=.30, rr=-.80, rb=-1.30, hb=.93, ht=.78, z=1.39, bp=-.12, cq=-.86, pil=.85, bul=.014, rd=.0), door=(.74, -.14), door2=-1.02))
    c.body(); c.cabin(); c.flares(); izgara(c, .69, 1.42, .17, 5); yuvarlak(c, (.46, .635), .69, .072); tampon(c, 'trim', .13); stop(c, .58, .75, .34, .17, 4); serit(c, .50, .06, 'trim'); return bit(c)
def aslan():
    c = Car(Y('aslan', wb=2.50, Lf=2.12, Lr=2.10, W=1.66, r=.30, top=[(-2.10, .93), (-1.4, .97), (.8, .94), (2.12, .88)], cab=dict(ws=.92, rf=.34, rr=-.82, rb=-1.34, hb=.93, ht=.78, z=1.42, bp=-.12, cq=-.88, pil=.85, bul=.014, rd=.0), door=(.78, -.14), door2=-1.04))
    c.body(); c.cabin(); c.flares(); izgara(c, .73, .70, .21, 7, True); kare(c, .60, .73, .26, .15); tampon(c, 'chrome', .12); stop(c, .52, .77, .50, .13, 4); serit(c, .64, .026); serit(c, .34, .05); return bit(c)
def kartopu():
    c = Car(Y('kartopu', wb=2.46, Lf=2.00, Lr=2.02, W=1.64, rt=.10, top=[(-2.02, .93), (-1.4, .95), (.78, .93), (2.0, .85)], cab=dict(ws=.90, rf=.32, rr=-1.66, rb=-1.94, hb=.93, ht=.79, z=1.44, bp=-.12, cq=-1.86, pil=.87, bul=.014, rd=.0), door=(.76, -.14), door2=-1.0))
    c.body(); c.cabin(); c.flares(); izgara(c, .69, .90, .14, 4); kare(c, .61, .69, .18, .14); tampon(c, 'trim', .12); stop(c, .68, .74, .14, .28, 2); serit(c, .54, .05, 'trim')
    for sy in (1, -1): c.add(box('prt', -.62, sy * .52, 1.475, 1.7, .025, .025, M['chrome'], bev=.008))
    return bit(c)
def firtina():
    c = Car(Y('firtina', wb=2.44, Lf=2.10, Lr=1.96, W=1.70, r=.31, fl=.05, sm=.16, rc=.09, rn=.3, waist=.62, top=[(-1.96, .90), (-1.4, .93), (.6, .88), (2.10, .74)], cab=dict(ws=.72, rf=.04, rr=-.70, rb=-1.62, hb=.90, ht=.72, z=1.26, bp=None, cq=-.86, pil=.85, bul=.03), door=(.62, -.62), ks=-.42, ex=[(.42, .2), (.54, .2), (-.42, .2), (-.54, .2)]))
    c.body(); c.cabin(); c.flares(); izgara(c, .60, 1.36, .13, 3); yuvarlak(c, (.44, .62), .605, .068); tampon(c, 'trim', .10, -.05); c.decal('x', -1, c.rect(0, .73, 1.44, .13), M['lens'], .008, False, 3, 10); stop(c, .56, .73, .30, .10, 3); serit(c, .50, .07, 'stripe')
    for y in (.16, -.16):
        for a, b in ((.86, 2.02), (-1.88, -1.70)): c.decal('z', 1, [(a, y - .08), (b, y - .08), (b, y + .08), (a, y + .08)], M['stripe'], .010, False, 4, 10)
    return bit(c)
def toraman():
    c = Car(Y('toraman', wb=2.95, Lf=2.20, Lr=2.45, W=1.76, r=.36, zb=.27, fl=.05, top=[(-2.45, 1.06), (-.9, 1.06), (.9, 1.06), (2.20, .98)], cab=dict(ws=1.02, rf=.52, rr=-.34, rb=-.52, hb=.94, ht=.80, z=1.68, bp=None, cq=-.30, pil=.87, bul=.012, rd=0), door=(.88, -.36), pz=(.46, .62), ks=.06, sira=0))
    c.body(); c.cabin(); c.flares(); izgara(c, .84, .86, .20, 5); kare(c, .64, .84, .22, .18); tampon(c, 'trim', .16, .10); stop(c, .78, .80, .13, .34, 3)
    cut = box('ks', -1.55, 0, 1.02, 1.62, 1.50, .72, M['steel']); n0 = len(c.b.data.materials); c.b.data.materials.append(M['steel']); boolean(c.b, cut)
    for p in c.b.data.polygons:
        g = p.center
        if -2.37 < g.x < -.73 and abs(g.y) < .755 and g.z > .655 and (abs(abs(g.y) - .75) < .008 or abs(g.z - .66) < .008 or abs(g.x + 2.36) < .008 or abs(g.x + .74) < .008): p.material_index = n0
    for sy in (1, -1): c.add(cyl('rb', .035, .035, .62, 10, M['chrome'], loc=(-.72, sy * .66, 1.36)))
    c.add(cyl('rbu', .035, .035, 1.36, 10, M['chrome'], loc=(-.72, 0, 1.67), rot=(math.pi / 2, 0, 0))); return bit(c)
def cinar():
    c = Car(Y('cinar', wb=2.74, Lf=2.28, Lr=2.24, W=1.76, r=.315, rc=.07, sm=.12, top=[(-2.24, .95), (-1.5, .99), (.86, .95), (2.28, .84)], cab=dict(ws=.98, rf=.34, rr=-.90, rb=-1.52, hb=.92, ht=.76, z=1.42, bp=-.12, cq=-.94, pil=.85, bul=.02, rd=.01), door=(.84, -.16), door2=-1.12, ex=[(.5, .2), (-.5, .2)]))
    c.body(); c.cabin(); c.flares(); izgara(c, .72, .62, .20, 7, True); lamp(c, 1, [(.36, .64), (.80, .65), (.82, .79), (.38, .80)], [c.oval(.48, .72, .058, .058, 14), c.oval(.66, .72, .058, .058, 14)]); tampon(c, 'paint', .15); stop(c, .60, .80, .42, .14, 3); serit(c, .52, .035); return bit(c)
def anadolu():
    c = Car(Y('anadolu', wb=2.30, Lf=1.92, Lr=1.86, W=1.62, r=.30, sm=.20, rc=.10, rn=.34, rt=.22, waist=.6, fl=.045, sharp=34, top=[(-1.86, .92), (-1.3, .95), (.5, .88), (1.92, .70)], cab=dict(ws=.60, rf=-.06, rr=-.95, rb=-1.70, hb=.90, ht=.72, z=1.25, bp=None, cq=-1.0, pil=.85, bul=.03), door=(.5, -.70), ks=-.52, sira=0, pz=(.32, .58)))
    c.body(); c.cabin(); c.flares(); izgara(c, .52, .70, .10, 3); yuvarlak(c, (.58,), .60, .088); tampon(c, 'chrome', .07, -.03); yuvarlak and None
    for y in (.44, .60): c.decal('x', -1, c.oval(y, .74, .062, .062, 14), M['chrome'], .010, True, 2, 1); c.decal('x', -1, c.oval(y, .74, .052, .052, 14), M['tail'], .018, True, 2, 1)
    serit(c, .46, .03, 'stripe'); return bit(c)
def yildirim():
    c = Car(Y('yildirim', wb=2.40, Lf=1.92, Lr=1.68, W=1.68, r=.305, rc=.075, sm=.10, rn=.26, rt=.12, fl=.045, waist=.66, top=[(-1.68, .95), (-1.2, .97), (.78, .93), (1.92, .80)], cab=dict(ws=.96, rf=.30, rr=-1.12, rb=-1.60, hb=.92, ht=.76, z=1.41, bp=-.34, cq=-1.12, pil=.86, bul=.02, rd=.0), door=(.82, -.36), ex=[(.42, .2), (.52, .2)], pz=(.32, .62)))
    c.body(); c.cabin(); c.flares(); izgara(c, .66, .80, .09, 2); lamp(c, 1, [(.44, .60), (.78, .61), (.79, .74), (.44, .73)], [c.oval(.54, .67, .052, .052, 14), c.oval(.68, .675, .052, .052, 14)]); c.decal('x', 1, c.rect(0, .34, 1.1, .14), M['dark'], .008, False, 3, 8); tampon(c, 'paint', .16); stop(c, .64, .80, .20, .24, 2); serit(c, .48, .035, 'stripe')
    c.add(box('rrs', -1.42, 0, 1.40, .26, 1.18, .035, M['trim'], bev=.014)); return bit(c)
def reis():
    c = Car(Y('reis', wb=2.92, Lf=2.42, Lr=2.38, W=1.86, r=.34, rc=.09, sm=.14, rn=.28, rt=.24, fl=.035, sharp=30, top=[(-2.38, .98), (-1.6, 1.03), (.86, .99), (2.42, .86)], cab=dict(ws=1.00, rf=.32, rr=-.96, rb=-1.70, hb=.91, ht=.74, z=1.45, bp=-.14, cq=-1.0, pil=.85, bul=.028, rd=.012), door=(.86, -.18), door2=-1.18, ex=[(.52, .2), (.64, .2), (-.52, .2), (-.64, .2)], pz=(.36, .62)))
    c.body(); c.cabin(); c.flares(); izgara(c, .72, .66, .26, 8, True); lamp(c, 1, [(.40, .66), (.86, .69), (.88, .80), (.42, .82)], [c.oval(.53, .74, .055, .055, 14), c.oval(.70, .75, .055, .055, 14)]); c.decal('x', 1, c.rect(0, .32, 1.2, .13), M['dark'], .008, False, 3, 8); tampon(c, 'paint', .17); stop(c, .64, .82, .42, .12, 2); serit(c, .50, .022); return bit(c)
def serce():
    c = Car(Y('serce', wb=2.40, Lf=1.96, Lr=1.98, W=1.60, rc=.08, sm=.10, rn=.24, rt=.2, top=[(-1.98, .87), (-1.36, .93), (.74, .90), (1.96, .84)], cab=dict(ws=.86, rf=.32, rr=-.78, rb=-1.24, hb=.92, ht=.78, z=1.41, bp=-.12, cq=-.84, pil=.85, bul=.02, rd=.0), door=(.72, -.14), door2=-1.0))
    c.body(); c.cabin(); c.flares(); izgara(c, .70, .98, .17, 9); yuvarlak(c, (.62,), .70, .092); tampon(c, 'chrome', .09); stop(c, .64, .72, .14, .20, 2); serit(c, .62, .016); return bit(c)
def karinca():
    c = Car(Y('karinca', wb=2.62, Lf=1.98, Lr=2.12, W=1.72, r=.31, rt=.06, zb=.2, waist=.6, top=[(-2.12, 1.04), (.9, 1.04), (1.98, .90)], cab=dict(ws=1.14, rf=.52, rr=-1.98, rb=-2.07, hb=.94, ht=.86, z=1.80, bp=-.22, cq=-.30, pil=.86, bul=.012, rd=0, norear=0), door=(.98, -.24), ks=.10, sira=0, pz=(.38, .62)))
    c.body(); c.cabin(); c.flares(); izgara(c, .72, .74, .13, 4); kare(c, .62, .74, .22, .17); tampon(c, 'trim', .17, .02); stop(c, .77, .92, .10, .36, 3); serit(c, .58, .06, 'trim'); return bit(c)
def kaplan():
    c = Car(Y('kaplan', wb=2.52, Lf=1.98, Lr=2.02, W=1.78, r=.39, zb=.34, gap=.075, fl=.075, blkfl=True, rn=.12, rt=.08, top=[(-2.02, 1.14), (.8, 1.14), (1.98, 1.08)], cab=dict(ws=.84, rf=.52, rr=-1.84, rb=-1.98, hb=.94, ht=.86, z=1.86, bp=-.20, cq=-1.92, pil=.87, bul=.006, rd=0), door=(.72, -.22), door2=-1.02, ks=.06, pz=(.56, .74)))
    c.body(); c.cabin(); c.flares(); izgara(c, .92, .80, .24, 7, True); yuvarlak(c, (.62,), .92, .098); tampon(c, 'steel', .17, .16); stop(c, .78, .90, .12, .28, 3)
    c.add(cyl('ysy', .38, .38, .22, 32, M['rubber'], loc=(-2.17, -.25, 1.10), rot=(0, math.pi / 2, 0)), cyl('yst', .23, .23, .235, 24, M['chrome'], loc=(-2.17, -.25, 1.10), rot=(0, math.pi / 2, 0)))
    for k in range(4): c.add(cyl('prj', .075, .075, .07, 16, M['head'], loc=(.50, -.54 + k * .36, 1.96), rot=(0, math.pi / 2, 0)))
    c.add(box('prc', .46, 0, 1.92, .05, 1.36, .04, M['steel'])); return bit(c)
def dolmus():
    c = Car(Y('dolmus', wb=3.40, Lf=2.40, Lr=2.95, W=2.00, r=.36, zb=.27, rt=.08, rn=.22, waist=.55, top=[(-2.95, 1.12), (1.3, 1.12), (2.40, 1.02)], cab=dict(ws=1.72, rf=1.12, rr=-2.80, rb=-2.90, hb=.95, ht=.88, z=2.36, bp=.36, cq=-2.86, pil=.84, bps=(.62, .08, -.24, -.56, -.86), bul=.012, rd=0), door=(1.50, .30), ks=.62, sira=4, pz=(.42, .74)))
    c.body(); c.cabin(); c.flares(); izgara(c, .80, 1.0, .16, 4); kare(c, .74, .80, .24, .18); tampon(c, 'trim', .18, .06); stop(c, .90, .98, .11, .40, 3); serit(c, .72, .10, 'stripe'); serit(c, .60, .03, 'stripe'); c.add(box('tb', 1.02, 0, 2.47, .16, .95, .19, M['plate'], bev=.02)); return bit(c)
def dutdut():
    c = Car(Y('dutdut', wb=2.10, Lf=1.62, Lr=1.46, W=1.48, r=.27, rc=.10, sm=.18, rn=.34, rt=.16, nk=.3, waist=.62, sharp=34, top=[(-1.46, .92), (.6, .92), (1.62, .72)], cab=dict(ws=.86, rf=.24, rr=-.96, rb=-1.38, hb=.92, ht=.76, z=1.41, bp=-.30, cq=-1.0, pil=.86, bul=.03, rd=.01), door=(.72, -.32), ks=-.06, pz=(.32, .56)))
    c.body(); c.cabin(); c.flares(); izgara(c, .46, .60, .09, 3); yuvarlak(c, (.52,), .60, .096); tampon(c, 'chrome', .07, -.03); stop(c, .58, .70, .13, .19, 2); return bit(c)
def tekerlek(name, kind):
    if kind != 'd': return wheel(name, kind)
    out = [lathe('ty', [(-.40, .66), (-.5, .74)] + [((-.5 + i / 12), .85 + .15 * math.sin(math.pi * i / 12) ** .28) for i in range(13)] + [(.5, .74), (.40, .66)], 44, M['rubber'], axis='Y')]
    out.append(lathe('jnt', [(.40, .67), (.44, .64), (.36, .60), (.22, .55), (.20, .40), (.30, .34), (.32, .16), (.36, 0)], 40, M['chrome'], axis='Y')); out.append(lathe('jn2', [(-.40, .67), (.10, .55), (.10, .1)], 28, M['dark'], axis='Y'))
    for k in range(10): a = 2 * math.pi * k / 10; out.append(cyl('dl', .045, .045, .02, 10, M['dark'], loc=(.47 * math.cos(a), .212, .47 * math.sin(a)), rot=(math.pi / 2, 0, 0)))
    return join(out, name)
def wheel(name, kind):
    out = []; P = [(-.42, .74), (-.5, .79)]
    for i in range(13):
        t = i / 12; P.append(((-.5 + t) * 1.0, .85 + .15 * math.sin(math.pi * t) ** .28))
    P += [(.5, .79), (.42, .74)]
    out.append(lathe('ty', P, 52, M['rubber'], axis='Y'))
    dish = {'a': .16, 'b': -.12, 'c': .2}[kind]
    out.append(lathe('r1', [(.46, .8), (.47, .765), (.42, .74), (dish + .02, .70), (dish, .66)], 48, M['rim'], axis='Y'))
    out.append(lathe('r2', [(-.46, .8), (-.46, .74), (dish, .70)], 40, M['dark'], axis='Y'))
    out.append(lathe('hb', [(dish + .1, 0), (dish + .1, .1), (dish + .06, .19), (dish - .08, .22)], 24, M['rim'], axis='Y'))
    n = {'a': 6, 'b': 5, 'c': 12}[kind]; w = {'a': .15, 'b': .2, 'c': .045}[kind]
    for k in range(n):
        for tw in ((0,) if kind != 'c' else (.16, -.16)):
            S = []
            for q, ww in ((.14, w * 1.15), (.4, w * .8), (.7, w)):
                y = dish + .08 - q * .05; S.append([(-ww / 2, y, q), (ww / 2, y, q), (ww / 2 * .8, y - .12, q), (-ww / 2 * .8, y - .12, q)])
            b = loft('sp', S, M['rim'])
            if tw: b.data.transform(Matrix.Translation((0, 0, .42)) @ Matrix.Rotation(tw, 4, 'Y') @ Matrix.Translation((0, 0, -.42)))
            b.data.transform(Matrix.Rotation(2 * math.pi * k / n, 4, 'Y')); out.append(b)
    out.append(cyl('dsc', .56, .56, .06, 36, M['disc'], loc=(0, dish - .2, 0), rot=(math.pi / 2, 0, 0)))
    for k in range(5):
        a = 2 * math.pi * k / 5; out.append(cyl('n', .024, .024, .05, 6, M['chrome'], loc=(.12 * math.cos(a), dish + .1, .12 * math.sin(a)), rot=(math.pi / 2, 0, 0)))
    return join(out, name)



if __name__ == '__main__':
    L = [poyraz, simsek, aslan, kartopu, firtina, toraman, cinar, anadolu, yildirim, reis, serce, karinca, kaplan, dolmus, dutdut]; objs = []; spec = {}; i, n = int(sys.argv[1]), int(sys.argv[2])
    for k, f in enumerate(L):
        if k % n != i: continue
        c = f(); v = c.v; ob = c.finish(); objs.append(ob); deck = -v['Lr'] + .1
        spec[v['id']] = dict(wb=v['wb'], r=v['r'], W=v['W'], Lf=v['Lf'], Lr=v['Lr'], fl=v['fl'], z=v['cab']['z'], ex=v['ex'], otur=v['otur'], dirk=v['dirk'], deck=round(sprof(v['top'], deck, v['sm']), 3), ws=[v['cab']['ws'], v['cab']['rf']], pz=v['pz']); print(ob.name, len(ob.data.polygons), flush=True)
    if i == 0:
        for k in 'abcd': objs.append(tekerlek('dr_' + k, k))
    export(os.path.join(OUT, 'araba%d.glb' % i), objs); json.dump(spec, open(os.path.join(OUT, 'araba%d.json' % i), 'w'))
