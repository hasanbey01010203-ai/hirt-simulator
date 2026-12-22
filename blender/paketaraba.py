import json, struct, os, glob, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models'); CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
blob = bytearray(); mats = {}; out = {}; spec = {}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
for f in sorted(glob.glob(D + '/araba?.glb')):
    spec.update(json.load(open(f[:-3] + 'json'))); b = open(f, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + jl]); bn = b[28 + jl:]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = NC[a['type']]; dt = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or dt.itemsize * n; return np.array(np.ndarray((a['count'], n), dt, bn, o, (st, dt.itemsize)))
    for nd in g['nodes']:
        if 'mesh' not in nd: continue
        pr = []
        for p in g['meshes'][nd['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION']).astype('f4'); N = acc(p['attributes']['NORMAL']); I = acc(p['indices']).ravel(); m = g['materials'][p['material']]['name'].split('.')[0]
            lo, hi = P.min(0), P.max(0); s = np.maximum((hi - lo) / 65535, 1e-9); Q = np.rint((P - lo) / s).astype('<u2'); Nq = np.clip(np.rint(N * 127), -127, 127).astype('i1')
            U, ix, inv = np.unique(np.concatenate([Q.astype('i4'), Nq.astype('i4')], 1), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); Q, Nq, I = Q[ix], Nq[ix], inv[I]
            pr.append([m, len(Q), len(I), put(Q), put(Nq), put(I.astype('<u2')), [round(float(x), 5) for x in lo], [float('%.6g' % x) for x in s]])
        out[nd['name'].split('.')[0]] = pr
j = json.dumps(dict(m=out, s=spec), separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(D + '/../varlik/araba.bin', 'wb').write(struct.pack('<I', len(j)) + j + bytes(blob)); print(len(out), (len(j) + len(blob)) // 1024, 'KB', sorted({q[0] for v in out.values() for q in v}))
