# npz -> insan.bin (tek ikili dosya: [u32 json boyu][json][veri])
import numpy as np, glob, json, os, struct
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models'); Z = {}
for f in sorted(glob.glob(D + '/h_*.npz')):
    z = np.load(f)
    for k in z.files: a, q = k.split('|'); Z.setdefault(a, {})[q] = z[k]
blob = bytearray(); out = {}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
lo, hi = np.array([-.35, -.70, -.05]), np.array([.35, .70, 1.95])
for k, d in sorted(Z.items()):
    P = np.rint((d['p'] - lo) / (hi - lo) * 65535).clip(0, 65535).astype('<u2'); N = np.rint(d['n'] * 127).clip(-127, 127).astype('i1'); n = len(P)
    # sıra: konum u16x3, normal i8x3, ao u8, maske u8, kemik u8x4, ağırlık u8x4, dizin u16
    out[k] = [n, len(d['t']) * 3, put(P), put(N), put(np.rint(d['a'] * 255).clip(0, 255).astype('u1')), put(d['m'].astype('u1')), put(d['i']), put(d['w']), put(d['t'].astype('<u2').ravel())]
import re
B = re.search(r"^B = '([^']+)'", open(os.path.join(D, '../blender/insan.py')).read(), re.M).group(1).split()
j = json.dumps(dict(p=out, lo=lo.tolist(), hi=hi.tolist(), b=B), separators=(',', ':')).encode()
while len(j) % 4: j += b' '
os.makedirs(D + '/../varlik', exist_ok=True); open(D + '/../varlik/insan.bin', 'wb').write(struct.pack('<I', len(j)) + j + bytes(blob)); print(len(out), 'parça', (len(j) + len(blob)) // 1024, 'KB')
