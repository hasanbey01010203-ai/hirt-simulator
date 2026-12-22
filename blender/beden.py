from insan import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
S = lambda f: (lambda P: f(ay(P)))
KES = 1.500
def renk_kafa(P):       # 1 dudak, 2 ağız içi, 3 yanak/burun kızarıklığı, 4 sakal gölgesi alanı
    p = ay(P) - V(0, 0, HC); x, y, z = p.T; m = np.zeros(len(P))
    m[(z < -.070) & (x > -.01) & (z > -.135) | (np.abs(z + .036) < .008) & (x > .07) & (y < .028)] = 4
    u = np.minimum(cone(p, (.0885, .004, -.0475), (.0745, .0262, -.0528), .0050, .0026), cone(p, (.0868, .003, -.0600), (.0745, .0252, -.0545), .0062, .0028)); m[(u < .0016) & (x > .072)] = 1
    m[(np.abs(z + .0536) < .0012) & (y < .022) & (x < .0855) & (x > .05)] = 2; return m
w = sys.argv[1]
if w == 'kafa':
    parca('kafa', S(lambda P: np.maximum(ten(P), KES - P[:, 2])), (-.14, -.12, 1.49), (.14, .12, 1.78), .0021, 9000, 2600, renk_kafa, kafali=True, sil=lambda P: P[:, 2] < KES + .0022, aof=S(ten))
elif w == 'govde':
    f = S(govde); parca('govde', f, (-.2, -.62, .06), (.2, .62, 1.53), .0065, 5200, 1700, sil=lambda P: (P[:, 2] > KES + .009) | ((ay(P) - WR) @ D2 > .006) & (np.abs(P[:, 1]) > .3) | (P[:, 2] < .105))
elif w == 'uclar':
    parca('eller', S(el), (-.09, -.66, .74), (.13, .66, 1.05), .0030, 3400, 900, sil=lambda P: (ay(P) - WR) @ D2 < 0, aof=S(el))
    parca('ayaklar', S(ayak), (-.12, -.19, -.01), (.2, .19, .15), .0032, 2400, 500, sil=lambda P: P[:, 2] > .112)
kaydet(OUT + '/h_' + w + '.npz')
