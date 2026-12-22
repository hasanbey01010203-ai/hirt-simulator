# İşaretli uzaklık alanı araçları + surface nets (yalnız numpy)
import numpy as np
V = lambda *a: np.array(a, 'f4')
def ln(a): return np.sqrt((a * a).sum(-1))
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def ell(P, c, r, rot=None):
    q = P - V(*c)
    if rot is not None: q = q @ np.asarray(rot, 'f4')
    r = V(*r); k0 = ln(q / r); k1 = ln(q / (r * r)); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def sph(P, c, r): return ln(P - V(*c)) - r
def cone(P, a, b, r1, r2):
    a = V(*a); ba = V(*b) - a; pa = P - a; h = np.clip(pa @ ba / (ba @ ba), 0, 1)
    return ln(pa - h[..., None] * ba) - (r1 + (r2 - r1) * h)
def rbox(P, c, h, r, ax=None):
    q = P - V(*c)
    if ax is not None: q = q @ np.asarray(ax, 'f4').T
    q = np.abs(q) - (V(*h) - r); return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def rotm(ax, a):
    c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], 'f4')
def _h(i, j, k): 
    n = (i * 374761393 + j * 668265263 + k * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def noise(P):
    i = np.floor(P).astype('i8'); f = P - i; u = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + _h(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c) * np.where(a, u[..., 0], 1 - u[..., 0]) * np.where(b, u[..., 1], 1 - u[..., 1]) * np.where(c, u[..., 2], 1 - u[..., 2])
    return (r * 2 - 1).astype('f4')
def grad(f, P, e=8e-4):
    g = np.stack([f(P + V(e, 0, 0)) - f(P - V(e, 0, 0)), f(P + V(0, e, 0)) - f(P - V(0, e, 0)), f(P + V(0, 0, e)) - f(P - V(0, 0, e))], -1)
    return g / np.maximum(ln(g), 1e-12)[..., None]
def nets(f, lo, hi, h, proj=3):
    lo = np.array(lo, 'f4'); n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    F = np.empty(n, 'f4')
    for s in range(0, n[0], 24):
        G = np.stack(np.meshgrid(ax[0][s:s + 24], ax[1], ax[2], indexing='ij'), -1).astype('f4'); F[s:s + 24] = f(G.reshape(-1, 3)).reshape(G.shape[:3])
    F[0] = F[-1] = 1; F[:, 0] = F[:, -1] = 1; F[:, :, 0] = F[:, :, -1] = 1
    S = F < 0; c = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    cut = lambda A, o: A[o[0]:n[0] - 1 + o[0], o[1]:n[1] - 1 + o[1], o[2]:n[2] - 1 + o[2]]
    cnt = sum(cut(S, o).astype('i1') for o in c); act = (cnt > 0) & (cnt < 8); idx = np.argwhere(act); ID = -np.ones(act.shape, 'i4'); ID[act] = np.arange(len(idx))
    C = np.stack([F[idx[:, 0] + o[0], idx[:, 1] + o[1], idx[:, 2] + o[2]] for o in c], 1); acc = np.zeros((len(idx), 3)); m = np.zeros(len(idx))
    for i, a in enumerate(c):
        for j, b in enumerate(c):
            if j > i and sum(abs(x - y) for x, y in zip(a, b)) == 1:
                k = (C[:, i] < 0) != (C[:, j] < 0); t = np.where(k, C[:, i] / np.where(k, C[:, i] - C[:, j], 1), 0)[:, None]
                acc += np.where(k[:, None], np.array(a) + t * (np.array(b) - np.array(a)), 0); m += k
    P = (lo + h * (idx + acc / m[:, None])).astype('f4'); Q = []
    for d in range(3):
        u, w = (d + 1) % 3, (d + 2) % 3; sl = [slice(1, n[i] - 1) for i in range(3)]; sl[d] = slice(0, n[d] - 1); s2 = list(sl); s2[d] = slice(1, n[d])
        A, B = S[tuple(sl)], S[tuple(s2)]; e = np.argwhere(A != B); off = np.ones(3, int); off[d] = 0; e = e + off; fl = S[e[:, 0], e[:, 1], e[:, 2]]
        def cell(du, dw): x = e.copy(); x[:, u] -= du; x[:, w] -= dw; return ID[x[:, 0], x[:, 1], x[:, 2]]
        q = np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1); q[~fl] = q[~fl][:, ::-1]; Q.append(q)
    Q = np.concatenate(Q); Q = Q[(Q >= 0).all(1)]
    for _ in range(proj):
        d = f(P); g = grad(f, P); st = np.clip(d, -h * .6, h * .6)[:, None] * g; P = P - st * .8
    return P, Q
