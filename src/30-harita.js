// ---------- Fırtına Mahallesi haritası ----------
const HN = 8, HM = 7, HX = 58, HZ = 56; // düğüm sayısı ve aralıkları
const BOLGE = { yokus: 'Yokuşlu Sokaklar', yeni: 'Yeni Yapılaşma', sanayi: 'Oto Sanayi', apart: 'Apartmanlar', pazar: 'Pazar Yeri', eski: 'Eski Mahalle', meydan: 'Merkez Meydan', spor: 'Spor Alanı', merkez: 'Çarşı', dugun: 'Düğün ve Eğlence', park: 'Çınaraltı Parkı', sahil: 'Sahil Yolu' };
const PLAN = [['yeni', 'yeni', 'yeni', 'yokus', 'yokus', 'yokus', 'yokus'], ['sanayi', 'sanayi', 'apart', 'apart', 'yokus', 'yokus', 'yokus'], ['sanayi', 'pazar', 'eski', 'eski', 'apart', 'apart', 'apart'], ['spor', 'eski', 'eski', 'meydan', 'merkez', 'apart', 'apart'], ['spor2', 'eski', 'merkez', 'merkez', 'merkez', 'dugun', 'park'], ['sahil', 'sahil', 'sahil', 'sahil', 'sahil', 'sahil', 'sahil']];
// [kimlik, tabela, tür, sütun, satır, tabela rengi]
const MEKAN = [
  ['bakkal', 'BAKKAL RIZA', 'bakkal', 2, 3, '#1d5f3a'], ['berber', 'KUAFÖR CEMAL', 'berber', 2, 3, '#8c1f2b'], ['doner', 'USTA DÖNER', 'doner', 3, 4, '#b3261e'], ['kahve', 'FIRTINA KIRAATHANESİ', 'kahve', 2, 2, '#4a2c17'], ['cayci', 'CAN ÇAY OCAĞI', 'kahve', 3, 4, '#7a3b12'],
  ['ev', 'HUZUR APT.', 'ev', 2, 2, '#444'], ['giyim', 'RACON GİYİM', 'giyim', 4, 3, '#16161a'], ['ayakkabi', 'SİVRİ BURUN KUNDURA', 'giyim', 4, 3, '#5a3414'], ['spor', 'KAPLAN GYM', 'spor', 0, 3, '#c78a00'], ['sanayi', 'NURİ OTO TAMİR', 'oto', 0, 1, '#1f4f8c'],
  ['modifiye', 'YILDIRIM MODİFİYE', 'oto', 1, 1, '#a01717'], ['galeri', 'ÇİÇEK OTO GALERİ', 'galeri', 0, 2, '#0f6b52'], ['lastik', 'PATLAK LASTİK', 'oto', 0, 1, '#333'], ['yikama', 'PIRIL OTO YIKAMA', 'oto', 1, 1, '#1b7fb0'], ['market', 'MAHALLE MARKET', 'bakkal', 4, 4, '#c2410c'],
  ['telefon', 'ALO TELEFONCU', 'telefon', 4, 4, '#5b21b6'], ['banka', 'KUMBARA BANK', 'banka', 4, 3, '#0b4a7a'], ['eczane', 'ŞİFA ECZANESİ', 'telefon', 3, 4, '#b91c1c'], ['firin', 'TAŞ FIRIN', 'bakkal', 1, 3, '#92541a'], ['manav', 'MANAV HÜSEYİN', 'bakkal', 1, 3, '#2f7a2f'],
  ['kasap', 'KASAP ŞÜKRÜ', 'bakkal', 1, 4, '#991b1b'], ['kuruyemis', 'ÇITIR KURUYEMİŞ', 'bakkal', 2, 4, '#a16207'], ['muhtar', 'MUHTARLIK', 'banka', 3, 4, '#1e3a5f'], ['dugun', 'SARAY DÜĞÜN SALONU', 'dugun', 5, 4, '#a21caf'], ['cigkofte', 'ACI ÇİĞKÖFTE', 'doner', 2, 4, '#7f1d1d'],
  ['okey', 'DOSTLAR OKEY SALONU', 'kahve', 4, 4, '#14532d'], ['internet', 'TURBO İNTERNET KAFE', 'telefon', 2, 4, '#1d4ed8'], ['pideci', 'KARADENİZ PİDE', 'doner', 4, 3, '#9a3412'], ['tatlici', 'BALLI TATLICI', 'bakkal', 3, 4, '#be185d'], ['terzi', 'TERZİ MÜNEVVER', 'giyim', 1, 3, '#334155'],
  ['cicekci', 'PAPATYA ÇİÇEK', 'bakkal', 4, 4, '#15803d'], ['hurdaci', 'HURDACI NECO', 'oto', 0, 2, '#57534e'], ['nalbur', 'NALBUR İSMET', 'bakkal', 1, 4, '#854d0e'], ['kiraat', 'EMEKLİLER LOKALİ', 'kahve', 5, 3, '#3f3f46'], ['pastane', 'SÜMBÜL PASTANESİ', 'bakkal', 5, 2, '#db2777'],
  ['kuyumcu', 'ALTIN KUYUMCU', 'telefon', 4, 4, '#a37c00'], ['surucu', 'DÜMEN SÜRÜCÜ KURSU', 'banka', 5, 3, '#dc2626'], ['kokorec', 'KOKOREÇÇİ SIRRI', 'doner', 2, 5, '#78350f'], ['balikci', 'BALIKÇI TEMEL', 'doner', 3, 5, '#075985'], ['caybahce', 'MARTI ÇAY BAHÇESİ', 'kahve', 4, 5, '#0e7490'],
  ['nargile', 'DUMAN KAFE', 'kahve', 5, 5, '#3b0764'], ['tesisat', 'TESİSATÇI KADİR', 'oto', 1, 4, '#0c4a6e'], ['emlak', 'GÜVEN EMLAK', 'banka', 4, 2, '#065f46'], ['kirtasiye', 'KALEM KIRTASİYE', 'bakkal', 5, 2, '#4338ca'], ['dugunev', 'GELİNLİK SARAYI', 'giyim', 5, 4, '#9d174d'], ['fotograf', 'FOTO ŞİPŞAK', 'telefon', 2, 3, '#0f172a'], ['tupcu', 'AYGAZOZ TÜP SU', 'bakkal', 3, 2, '#1e40af']];
const M_ = {}; for (const m of MEKAN) M_[m[0]] = { id: m[0], ad: m[1], tur: m[2], i: m[3], j: m[4], renk: m[5] };
const tep = (x, z) => 13.5 * yum(20, 190, x) * yum(-18, -165, z) + 1.6 * yum(-60, -200, x) * yum(-40, -180, z) - 3.2 * yum(172, 186, z);
const H = {
  dug: [], blok: [], yol: [], engel: new Map(), kapi: [], lamba: [], bos: [], park: [], yaya: [], w: [],
  yuk(x, z) { return tep(x, z); },
  zemin(x, z) { const b = this.blokBul(x, z); return tep(x, z) + (b ? .15 : 0) + (this.sahne && Math.abs(x - this.sahne[0]) < 5 && Math.abs(z - this.sahne[1]) < 3.5 ? .2 : 0) + (z > 173 && z < 186 ? 3.2 * yum(172, 186, z) + .15 : 0); },
  blokBul(x, z) { const i = Math.floor((x / HX) + 3.5), j = Math.floor(z / HZ + 3); for (let a = i - 1; a <= i + 1; a++) for (let c = j - 1; c <= j + 1; c++) { const b = this.bi[a + ',' + c]; if (b && this.icinde(b.p, x, z)) return b; } return null; },
  icinde(P, x, z) { for (let k = 0; k < P.length; k++) { const a = P[k], b = P[(k + 1) % P.length]; if ((b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]) < 0) return false; } return true; },
  bolgeAd(x, z) { const b = this.blokBul(x, z); if (b) return BOLGE[b.tur === 'spor2' ? 'spor' : b.tur]; const i = kis(Math.floor(x / HX + 3.5), 0, 6), j = kis(Math.floor(z / HZ + 3), 0, 5); return z > 160 ? BOLGE.sahil : BOLGE[PLAN[j][i] === 'spor2' ? 'spor' : PLAN[j][i]]; },
  engelEkle(o) { // {x,z,hx,hz,c,s} yönlü kutu ya da {x,z,r}
    const R = o.r || Math.hypot(o.hx, o.hz); for (let a = Math.floor((o.x - R) / 8); a <= Math.floor((o.x + R) / 8); a++) for (let b = Math.floor((o.z - R) / 8); b <= Math.floor((o.z + R) / 8); b++) { const k = a * 4096 + b; if (!this.engel.has(k)) this.engel.set(k, []); this.engel.get(k).push(o); } return o;
  },
  // daireyi engellerden dışarı iter; dönen: çarpma normali ya da null
  it(p, r, atla) {
    let n = null; for (let t = 0; t < 2; t++) { const L = this.engel.get(Math.floor(p.x / 8) * 4096 + Math.floor(p.z / 8)); if (L) for (const o of L) { if (o === atla || o.kapali || (p.y ?? 0) > (o.ust ?? 1e9) || (p.y ?? 0) < (o.alt ?? -50)) continue; if (o.r) { const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz), m = r + o.r; if (d < m && d > 1e-5) { p.x = o.x + dx / d * m; p.z = o.z + dz / d * m; n = [dx / d, dz / d, o]; } } else {
      const dx = p.x - o.x, dz = p.z - o.z, a = dx * o.c + dz * o.s, b = -dx * o.s + dz * o.c, ca = kis(a, -o.hx, o.hx), cb = kis(b, -o.hz, o.hz); let ea = a - ca, eb = b - cb, d = Math.hypot(ea, eb); if (d < r) { let na, nb, it; if (d > 1e-5) { na = ea / d; nb = eb / d; it = r - d; } else { const pa = o.hx - Math.abs(a), pb = o.hz - Math.abs(b); if (pa < pb) { na = Math.sign(a) || 1; nb = 0; it = pa + r; } else { na = 0; nb = Math.sign(b) || 1; it = pb + r; } } const nx = na * o.c - nb * o.s, nz = na * o.s + nb * o.c; p.x += nx * it; p.z += nz * it; n = [nx, nz, o]; } } } } return n;
  },
  // kamera ışını: engele kadar olan uzaklık
  isin(x, y, z, dx, dy, dz, L) { for (let t = .3; t < L; t += .22) { const px = x + dx * t, py = y + dy * t, pz = z + dz * t; if (py < this.zemin(px, pz) + .18) return t - .2; const E_ = this.engel.get(Math.floor(px / 8) * 4096 + Math.floor(pz / 8)); if (E_) for (const o of E_) { if (o.r || o.saydam || py > (o.ust ?? 1e9) || py < (o.alt ?? -50)) continue; const a = (px - o.x) * o.c + (pz - o.z) * o.s, b = -(px - o.x) * o.s + (pz - o.z) * o.c; if (Math.abs(a) < o.hx + .12 && Math.abs(b) < o.hz + .12) return Math.max(.4, t - .3); } } return L; },
  kur() {
    const r = Rst(41); this.bi = {};
    for (let i = 0; i < HN; i++) { this.dug[i] = []; for (let j = 0; j < HM; j++) { const k = i === 0 || j === 0 || i === HN - 1 || j === HM - 1 ? .5 : 1, m = (i === 3 || i === 4) && (j === 3 || j === 4) ? .25 : 1; this.dug[i][j] = { i, j, x: (i - 3.5) * HX + r.a(-8, 8) * k * m, z: (j - 3) * HZ + r.a(-7, 7) * k * m * (j === HM - 1 ? .1 : 1), n: [] }; } }
    const yg = (a, b) => (a.j === b.j ? (a.j === 3 || a.j === 4 || a.j === 6) : (a.i === 3 || a.i === 4)) ? 10 : a.j === b.j && a.j === 2 || a.i === b.i && a.i === 1 ? 8 : 6.6;
    const yol = (a, b) => { const g = yg(a, b), y = { a, b, g, L: Math.hypot(b.x - a.x, b.z - a.z) }; y.dx = (b.x - a.x) / y.L; y.dz = (b.z - a.z) / y.L; this.yol.push(y); a.n.push({ d: b, y }); b.n.push({ d: a, y }); return y; };
    for (let j = 0; j < HM; j++) for (let i = 0; i < HN; i++) { if (i < HN - 1) this.dug[i][j]['x'] !== undefined && (this.dug[i][j].dg = yol(this.dug[i][j], this.dug[i + 1][j])); if (j < HM - 1) this.dug[i][j].gn = yol(this.dug[i][j], this.dug[i][j + 1]); }
    const kes = (A, B) => { const [p, d] = A, [q, e] = B, t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / (d[0] * e[1] - d[1] * e[0]); return [p[0] + d[0] * t, p[1] + d[1] * t]; };
    for (let j = 0; j < HM - 1; j++) for (let i = 0; i < HN - 1; i++) {
      const a = this.dug[i][j], b = this.dug[i + 1][j], c = this.dug[i + 1][j + 1], d = this.dug[i][j + 1], K = [[a, b, a.dg], [b, c, b.gn], [c, d, d.dg], [d, a, a.gn]];
      const dk = ek => { const L = K.map(([p, q, y]) => { const l = Math.hypot(q.x - p.x, q.z - p.z), dx = (q.x - p.x) / l, dz = (q.z - p.z) / l, o = y.g / 2 + ek; return [[p.x - dz * o, p.z + dx * o], [dx, dz]]; }); return L.map((l, k) => kes(L[(k + 3) % 4], l)); };
      const B = { i, j, tur: PLAN[j][i], p: dk(0), ic: dk(2.3), k: K, mx: (a.x + b.x + c.x + d.x) / 4, mz: (a.z + b.z + c.z + d.z) / 4, lot: [], yay: dk(1.15) }; this.blok.push(B); this.bi[i + ',' + j] = B;
    }
    // yaya ağı: kaldırım köşeleri + karşıya geçişler
    let id = 0; for (const b of this.blok) { b.yn = b.yay.map((p, k) => { const n = { id: id++, x: p[0], z: p[1], n: [], b, k }; this.yaya.push(n); return n; }); for (let k = 0; k < 4; k++) { const p = b.yn[k], q = b.yn[(k + 1) % 4]; p.n.push(q); q.n.push(p); } }
    const bag = (p, q) => { if (p && q) { p.n.push(q); q.n.push(p); } }; for (const b of this.blok) { const s = this.bi[(b.i + 1) + ',' + b.j], a = this.bi[b.i + ',' + (b.j + 1)]; if (s) { bag(b.yn[1], s.yn[0]); bag(b.yn[2], s.yn[3]); } if (a) { bag(b.yn[3], a.yn[0]); bag(b.yn[2], a.yn[1]); } }
    for (const n of this.yaya) n.c = n.n.map(m => Math.hypot(m.x - n.x, m.z - n.z));
    for (const [x, z, hx, hz] of [[-212, 0, 2, 260], [212, 0, 2, 260], [0, -182, 260, 2], [0, 187.2, 260, 1]]) this.engelEkle({ x, z, hx, hz, c: 1, s: 0, saydam: 1 });
  },
  enYakin(x, z) { let e = null, m = 1e9; for (const n of this.yaya) { const d = (n.x - x) ** 2 + (n.z - z) ** 2; if (d < m) { m = d; e = n; } } return e; },
  rota(x0, z0, x1, z1) { // yaya ağında A*
    const a = this.enYakin(x0, z0), b = this.enYakin(x1, z1); if (a === b) return [[x1, z1]]; const g = new Map([[a, 0]]), on = new Map(), ac = [[0, a]], ka = new Set();
    while (ac.length) { let m = 0; for (let i = 1; i < ac.length; i++) if (ac[i][0] < ac[m][0]) m = i; const n = ac.splice(m, 1)[0][1]; if (n === b) break; if (ka.has(n)) continue; ka.add(n); for (let k = 0; k < n.n.length; k++) { const q = n.n[k], c = g.get(n) + n.c[k]; if (c < (g.get(q) ?? 1e9)) { g.set(q, c); on.set(q, n); ac.push([c + Math.hypot(q.x - b.x, q.z - b.z), q]); } } }
    const L = [[x1, z1]]; let n = b; while (n) { L.push([n.x, n.z]); n = on.get(n); } L.reverse(); if (L.length > 2 && Math.hypot(L[1][0] - x0, L[1][1] - z0) < Math.hypot(L[1][0] - L[0][0], L[1][1] - L[0][1])) L.shift(); return L;
  },
  yolRota(x0, z0, x1, z1) { // araç yol ağı
    let a, b, da = 1e9, db = 1e9; for (const s of this.dug) for (const n of s) { const p = Math.hypot(n.x - x0, n.z - z0), q = Math.hypot(n.x - x1, n.z - z1); if (p < da) { da = p; a = n; } if (q < db) { db = q; b = n; } }
    const g = new Map([[a, 0]]), on = new Map(), ac = [a], ka = new Set(); while (ac.length) { ac.sort((p, q) => g.get(p) - g.get(q)); const n = ac.shift(); if (n === b) break; if (ka.has(n)) continue; ka.add(n); for (const { d, y } of n.n) { const c = g.get(n) + y.L; if (c < (g.get(d) ?? 1e9)) { g.set(d, c); on.set(d, n); ac.push(d); } } }
    const L = [[x1, z1]]; let n = b; while (n) { L.push([n.x, n.z]); n = on.get(n); } return L.reverse();
  }
};
