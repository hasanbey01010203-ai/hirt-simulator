// ---------- Pozlar ve animasyonlar ----------
const PN = 58, sn = Math.sin, cs = Math.cos; // poz vektörü uzunluğu
class Poz {
  constructor() { this.v = new Float32Array(PN); } sil() { this.v.fill(0); this.v[54] = 1; return this; }
  kok(x, y, z) { this.v[0] = x; this.v[1] = y; this.v[2] = z; return this; } yer(k) { this.v[54] = k; return this; }
  kal(x, y = 0, z = 0) { this.v[3] = x; this.v[4] = y; this.v[5] = z; return this; } bel(x, y = 0, z = 0) { this.v[6] = x; this.v[7] = y; this.v[8] = z; return this; } gog(x, y = 0, z = 0) { this.v[9] = x; this.v[10] = y; this.v[11] = z; return this; } boy(x, y = 0, z = 0) { this.v[12] = x; this.v[13] = y; this.v[14] = z; return this; } kaf(x, y = 0, z = 0) { this.v[15] = x; this.v[16] = y; this.v[17] = z; return this; }
  // kol: ileri, yana açma, döndürme, dirsek bükme, ön kol çevirme
  kl(i, y = .1, d = 0, b = .15, c = 0) { const v = this.v; v[18] = i; v[19] = y; v[20] = d; v[21] = b; v[22] = c; return this; } kr(i, y = .1, d = 0, b = .15, c = 0) { const v = this.v; v[28] = i; v[29] = y; v[30] = d; v[31] = b; v[32] = c; return this; } kk(i, y, d, b, c) { return this.kl(i, y, d, b, c).kr(i, y, d, b, c); }
  el(x = 0, y = 0, z = 0, p = .3) { const v = this.v; v[24] = x; v[25] = y; v[26] = z; v[27] = p; return this; } er(x = 0, y = 0, z = 0, p = .3) { const v = this.v; v[34] = x; v[35] = y; v[36] = z; v[37] = p; return this; } ee(x, y, z, p) { return this.el(x, y, z, p).er(x, y, z, p); }
  // bacak: ileri, yana, diz, ayak taban eğimi (dünya), döndürme
  bl(i, y = .03, b = 0, a = 0, d = .12) { const v = this.v; v[38] = i; v[39] = y; v[40] = d; v[41] = b; v[42] = a; return this; } br(i, y = .03, b = 0, a = 0, d = .12) { const v = this.v; v[43] = i; v[44] = y; v[45] = d; v[46] = b; v[47] = a; return this; } bb(i, y, b, a, d) { return this.bl(i, y, b, a, d).br(i, y, b, a, d); }
  yuz(c = 0, k = 0, a = 0, a2 = a, g = 0, g2 = g) { const v = this.v; v[48] = c; v[49] = k; v[50] = a; v[51] = a2; v[52] = g; v[53] = g2; return this; }
}
const YURUYUS = { // yürüyüş tarzları: [salınım, kol açma, omuz, göğüs, eğim, zıplama, kol salınımı]
  normal: [1, .10, .06, 0, 0, 1, 1], racon: [.92, .30, .16, -.12, -.05, 1.3, .75], agir: [.82, .36, .22, -.14, -.07, .7, .55], zipir: [1.06, .16, .10, 0, .03, 2.6, 1.3], yorgun: [.78, .04, .05, .22, .14, .5, .5], salas: [.95, .16, .20, .10, .05, 1, .9], model: [1.02, .08, .16, -.08, -.03, .9, .7], sporcu: [1.05, .22, .10, -.06, .02, 1.6, 1.2], telasli: [1.12, .12, .05, .06, .10, 1, 1.4], teyze: [.74, .16, .14, .10, .08, .8, .6] };
const bacakAdim = (f, A, K) => { const s = Math.max(0, sn(f - PI * .92)), st = Math.max(0, sn(f + .55)) * .16; return [A * cs(f) + .04, .05 + st * (A / .5) + K * Math.pow(s, 1.25), (1 - yum(0, .9, Math.abs(acif(f)))) * -.24 + yum(.55, 0, Math.abs(acif(f - PI * 1.02))) * .62 + s * .25]; };
const temel = (p, t, Y, h) => { const s = sn(t * 1.5), k = sn(t * .42 + h) * .5 + .5, w = yum(.35, .65, k) * 2 - 1; return p.kok(w * .028, 0, 0).kal(0, 0, w * .035).bel(Y[3] * .3 + s * .008, 0, -w * .03).gog(Y[3] + s * .014, 0, -w * .012).boy(-Y[3] * .7).kaf(sn(t * .31 + h) * .05, sn(t * .23 + h * 2) * .22, 0).bl(.03 + (w < 0 ? .05 : 0), .07 + w * .03, .06 + (w < 0 ? .12 : 0), 0, .22).br(.03 + (w > 0 ? .05 : 0), .07 - w * .03, .06 + (w > 0 ? .12 : 0), 0, .22).kl(.02 + s * .02, .10 + Y[1] * .55, .1, .25 + s * .02).kr(.02 - s * .02, .10 + Y[1] * .55, .1, .25 - s * .02).ee(0, 0, 0, .45); };
const yurur = (p, f, v, Y, t) => {
  const kos = yum(2.1, 3.6, v), A = (kis(.20 + .165 * v, 0, .5) * (1 - kos) + kis(.48 + .045 * v, 0, .86) * kos) * Y[0], K = ara(1.0, 1.75, kos), l = bacakAdim(f, A, K), r = bacakAdim(f + PI, A, K), s = sn(f), c = cs(f), ka = A * ara(.75, 1.05, kos) * Y[6]; p.kok(-s * .022 * (1 - kos), Math.abs(sn(f + .4)) * (.012 * Y[5] * (1 - kos) + .075 * kos), 0).kal(.02 + kos * .10, c * .10 * (1 + kos * .5), s * .045).bel(Y[4] * .5 + kos * .06, -c * .08, -s * .03).gog(Y[3] + Y[4] * .5 + kos * .07 + .03, -c * (.08 + Y[2] * .7), -s * Y[2] * .7).boy(-Y[3] * .7 - kos * .06, c * .05, s * Y[2] * .25).kaf(-Y[4] * .6 - kos * .1, c * .05, s * Y[2] * .15)
    .bl(l[0], .02, l[1], l[2], .10).br(r[0], .02, r[1], r[2], .10).kl(-c * ka + Y[4] * .3 + kos * .12, .08 + Y[1] * .75 + kos * .08, .12 + kos * .2, ara(.28 + .22 * Math.max(0, -c), 1.5, kos)).kr(c * ka + Y[4] * .3 + kos * .12, .08 + Y[1] * .75 + kos * .08, .12 + kos * .2, ara(.28 + .22 * Math.max(0, c), 1.5, kos)).ee(0, 0, 0, ara(.45, .95, kos)); return p; };
const _t = (t, a, b) => yum(a, b, t); // zaman eğrisi
// ad: [süre (0: döngü), alt gövdeyi de kullanır mı, poz(p,t,c), yüz ifadesi]
const ANIM = {
  otur: [0, 1, (p, t) => p.yer(0).kok(0, -.41, -.05).kal(-.06).bel(.02).gog(.05 + sn(t * 1.4) * .01).kaf(.02, sn(t * .4) * .25).bb(1.42, .14, 1.42, 0, .1).kk(.62, .05, .15, .72).ee(0, 0, 0, .3)],
  otur_rahat: [0, 1, (p, t) => p.yer(0).kok(0, -.41, -.02).kal(-.28).bel(-.02).gog(.14).kaf(.12, sn(t * .3) * .3).bl(1.52, .16, 1.0, .1, .2).br(1.66, -.10, .75, .4, .7).kl(.1, 1.15, .2, .35).kr(.5, .1, .3, .8).ee(0, 0, 0, .35), 'havali'],
  direksiyon: [0, 1, (p, t, c) => { const d = c.dirk || 0; p.yer(0).kok(0, 0, 0).kal(-.30).bel(.04).gog(.12, 0, -d * .05).boy(.05).kaf(.04, d * .25).bb(1.36, .10, .82, .2, .05).kl(.92 + d * .30, .02, .25, .62 - d * .1).kr(.92 - d * .30, .02, .25, .62 + d * .1).ee(-.2, 0, 0, .95); }],
  yolcu: [0, 1, (p, t) => p.yer(0).kal(-.30).bel(.04).gog(.12).kaf(.04, sn(t * .3) * .5).bb(1.36, .12, .95, .1, .05).kk(.55, .05, .2, .75).ee(0, 0, 0, .3)],
  camdan_kol: [0, 1, (p, t, c) => { const d = c.dirk || 0; p.yer(0).kal(-.34).bel(.04).gog(.12, .08).boy(.05).kaf(.02, d * .25 + .1).bb(1.36, .12, .82, .2, .05).kl(.35, 1.05, .1, 1.1).kr(1.02 - d * .4, -.02, .2, .5).el(0, 0, 0, .3).er(-.2, 0, .1, .8); }, 'havali'],
  zipla: [.5, 1, (p, t) => p.yer(0).kok(0, .02, 0).gog(-.06).bl(.75, .05, 1.1, .5).br(.15, .05, .5, .6).kk(.6, .55, 0, .6).ee(0, 0, 0, .2)],
  dusus: [0, 1, (p, t) => p.yer(0).gog(.1).kaf(.15).bl(.45, .12, .8, .3).br(.2, .12, .5, .4).kl(.5 + sn(t * 9) * .3, 1.1, 0, .5).kr(.5 - sn(t * 9) * .3, 1.1, 0, .5).ee(0, 0, 0, .05), 'saskin'],
  inis: [.38, 1, (p, t) => { const k = sn(kis(t / .38, 0, 1) * PI); p.gog(.25 * k + .05).bel(.2 * k).bb(.15 + .8 * k, .08, .2 + 1.35 * k, 0).kk(-.2 * k, .35, 0, .5); }],
  cok: [0, 1, (p, t) => p.gog(.3).bel(.25).kaf(-.3).bb(1.05, .14, 1.75, .1, .25).kk(.45, .15, .1, .9).ee(0, 0, 0, .5)],
  comel: [0, 1, (p, t) => p.kal(.25).bel(.25).gog(.25).kaf(-.32, sn(t * .5) * .3).bb(1.95, .30, 2.42, .32, .3).kk(1.05, .28, .4, .45).ee(.3, 0, 0, .35), 'havali'],
  el_salla: [2.2, 0, (p, t) => p.kr(2.75, .45, -.3, .55 + sn(t * 11) * .30, 0).er(0, 0, sn(t * 11) * .25, .02).kaf(-.04, .05, .05), 'gulen'],
  selam: [1.6, 0, (p, t) => { const k = _t(t, 0, .25) - _t(t, 1.2, 1.6); p.kr(1.5 * k, .75 * k, 0, 2.15 * k + .2).er(0, 0, 0, .05).kaf(.16 * k); }, 'gulen'],
  el_goguste: [1.9, 0, (p, t) => { const k = _t(t, 0, .3) - _t(t, 1.5, 1.9); p.kr(.62 * k, .15, 1.05 * k, 1.75 * k + .1).er(0, 0, 0, .08).gog(.18 * k).kaf(.22 * k); }, 'gulen'],
  alkis: [0, 0, (p, t) => { const k = Math.abs(sn(t * 10)); p.kk(.95, .02 + k * .20, .55, 1.25).ee(0, 0, 0, .05).gog(.02, sn(t * 2) * .05).kaf(-.03, 0, sn(t * 3) * .06); }, 'gulen'],
  basparmak: [2.2, 0, (p, t) => { const k = _t(t, 0, .25) - _t(t, 1.9, 2.2); p.kr(1.15 * k, .12, .15, 1.15 * k + .1, -1.2 * k).er(0, 0, 0, 1).kaf(-.05, 0, .1 * k); }, 'havali'],
  gozluk_tak: [1.8, 0, (p, t) => { const k = _t(t, 0, .5) - _t(t, 1.2, 1.7); p.kk(1.35 * k, .12, .55 * k, 2.15 * k + .1).ee(0, 0, 0, .6).kaf(.12 * k - .14 * _t(t, 1.2, 1.6)); }, 'havali'],
  yaka_duzelt: [2, 0, (p, t) => { const k = _t(t, 0, .3) - _t(t, 1.6, 2); p.kk((.72 + sn(t * 9) * .06) * k, .12, .62 * k, 1.95 * k + .1).ee(0, 0, 0, .75).kaf(-.12 * k, sn(t * 4) * .2 * k).gog(-.08 * k); }, 'havali'],
  sac_duzelt: [2.4, 0, (p, t) => { const k = _t(t, 0, .4) - _t(t, 2, 2.4), s = sn(t * 4); p.kr((2.25 + s * .22) * k, .42 * k, .3 * k, 2.05 * k + .1).er(0, 0, 0, .35).kaf(.06 * k, -.15 * k, .12 * k); }, 'havali'],
  tespih: [0, 0, (p, t) => { const f = t * 4.6; p.kr(.42, .10, .2, 1.15 + sn(f) * .16).er(sn(f) * .5, 0, cs(f) * .35, .65).kl(-.18, .16, -.4, .55).gog(-.08); }, 'havali'],
  kol_kavustur: [0, 0, (p, t) => p.kl(.70, .02, .95, 1.62).kr(.60, .02, .95, 1.70).ee(0, 0, 0, .35).gog(-.06 + sn(t * 1.5) * .012).kaf(-.06, sn(t * .5) * .3), 'havali'],
  el_belde: [0, 0, (p, t) => p.kk(-.28, .72, .75, 1.55).ee(0, 0, 0, .3).gog(-.05).kaf(0, sn(t * .6) * .3)],
  el_cepte: [0, 0, (p, t) => p.kk(-.12, .20, .15, .55).ee(0, 0, 0, .6).gog(.02).kaf(.02, sn(t * .4) * .4)],
  telefon_bak: [0, 0, (p, t) => p.kl(.72, .04, .45, 1.55, -.9).el(-.2, 0, 0, .55).kr(.70, .05, .55, 1.45).er(0, 0, sn(t * 7) * .1, .6).boy(.18).kaf(.34).gog(.06)],
  telefon_konus: [0, 0, (p, t) => p.kr(1.0, .55, .4, 2.35).er(0, 0, 0, .6).kl(.4 + sn(t * 2.2) * .3, .22, .2, .9 + sn(t * 3.1) * .3).kaf(.02, sn(t * .7) * .3, -.14), 'konus'],
  selfie: [0, 0, (p, t) => p.kr(1.65, .32, .1, .18, -.3).er(-.3, 0, 0, .6).kl(.62, .35, .35, 1.9).el(0, 0, 0, .55).gog(-.06, .22).kaf(-.05, -.32, .18), 'gulen'],
  cay_ic: [3, 0, (p, t) => { const k = _t(t, .3, .9) - _t(t, 1.8, 2.4); p.kr(.62 + .62 * k, .08 + .1 * k, .35, 1.35 + .85 * k).er(0, 0, -.4 * k, .7).kaf(-.16 * k); }],
  ye: [3.2, 0, (p, t) => { const k = sn(t * 3.2) * .5 + .5; p.kk(.85 + .35 * k, .02, .55, 1.65 + .45 * k).ee(0, 0, 0, .7).kaf(.12 * k); }, 'cigne'],
  gul: [1.8, 0, (p, t) => p.gog(-.06 + sn(t * 16) * .025).kaf(-.12 + sn(t * 16) * .03), 'kahkaha'],
  kahkaha: [2.8, 0, (p, t) => { const s = sn(t * 14); p.bel(.22 + s * .02).gog(.22 + s * .04).kaf(-.22 + s * .04, sn(t * 2) * .2).kl(.55, .02, .9, 1.6).kr(.4, .02, .9, 1.7).ee(0, 0, 0, .2); }, 'kahkaha'],
  utan: [2.6, 0, (p, t) => { const k = _t(t, 0, .3) - _t(t, 2.1, 2.6); p.kr(1.32 * k, .20, .62 * k, 2.25 * k + .1).er(0, 0, 0, .12).boy(.2 * k).kaf(.30 * k, sn(t * 5) * .14 * k).gog(.14 * k); }, 'uzgun'],
  sinir: [2.2, 0, (p, t) => { const s = sn(t * 9); p.kk(.72 + s * .28, .32, .1, 1.15 - s * .4).ee(0, 0, 0, .2).gog(.10).kaf(.02 + s * .05, 0, 0); }, 'bagir'],
  bagir: [1.8, 0, (p, t) => p.kk(1.55, .42, -.2, 1.75).ee(0, 0, 0, .3).gog(.14).kaf(-.12), 'bagir'],
  isaret: [1.8, 0, (p, t) => { const k = _t(t, 0, .25) - _t(t, 1.4, 1.8); p.kr(1.5 * k, .12, 0, .1 + .1 * k).er(0, 0, 0, .55).gog(0, .16 * k); }],
  gel: [1.8, 0, (p, t) => p.kr(1.25, .16, -.2, 1.0 + sn(t * 8) * .5, 1.2).er(0, 0, 0, .3 + sn(t * 8) * .3).kaf(-.06), 'gulen'],
  omuz_silk: [1.6, 0, (p, t) => { const k = sn(kis(t / 1.6, 0, 1) * PI); p.kk(.35 * k, .35 * k + .1, -.8 * k, 1.35 * k + .15, 1.2 * k).ee(0, 0, 0, .1).kaf(0, 0, .16 * k).boy(.05 * k); }, 'saskin'],
  dusun: [0, 0, (p, t) => p.kr(1.02, .02, .62, 2.12).er(0, 0, 0, .7).kl(.62, .02, .95, 1.55).kaf(.05, sn(t * .8) * .16, .08), 'dusun'],
  esne: [2.8, 0, (p, t) => { const k = _t(t, .2, .9) - _t(t, 2, 2.8); p.kl(1.9 * k, .9 * k, 0, 1.4 * k + .1).kr(1.25 * k, .1, .6 * k, 2.2 * k + .1).ee(0, 0, 0, .2).gog(-.14 * k).kaf(-.22 * k); }, 'esne'],
  kasin: [2.2, 0, (p, t) => { const k = _t(t, 0, .3) - _t(t, 1.8, 2.2); p.kr(1.9 * k, .5 * k, .6 * k, 2.3 * k + .1).er(sn(t * 20) * .3, 0, 0, .5).kaf(.08 * k, .1 * k, -.12 * k); }],
  bagcik: [3, 1, (p, t) => p.kal(.35).bel(.45).gog(.45).kaf(-.1).bl(1.75, .08, 1.65, .05).br(.35, .06, 1.95, .8).kk(1.35, -.02, .3, .35).ee(.2, 0, sn(t * 10) * .2, .7)],
  konus1: [0, 0, (p, t, c) => { const s = sn(t * 2.7 + c.h), q = sn(t * 1.9 + c.h * 2); p.kr(.55 + s * .28, .16, -.2 + q * .3, 1.25 + q * .3, .5).er(0, 0, 0, .15 + .1 * s).kl(.12, .14, .1, .45 + q * .1).gog(-.02, s * .06).kaf(s * .05, q * .10, s * .05); }, 'konus'],
  konus2: [0, 0, (p, t, c) => { const s = sn(t * 3.1 + c.h), q = sn(t * 2.2 + c.h); p.kk(.62 + s * .2, .18, -.3 + q * .2, 1.2 + s * .25, .8).ee(0, 0, 0, .12).gog(0, q * .07).kaf(q * .06, s * .10); }, 'konus'],
  racon: [2.4, 0, (p, t) => { const k = _t(t, 0, .3) - _t(t, 2, 2.4); p.kr(.95 * k, .40, -.15, (1.2 + sn(t * 7) * .3) * k + .1, .4).er(0, 0, 0, .55).kl(-.18 * k, .42 * k + .1, .4, .5).gog(-.16 * k, -.14 * k).kaf(-.14 * k, .12 * k, .08 * k); }, 'racon'],
  sessiz_bakis: [2.8, 0, (p, t) => { const k = _t(t, 0, .8); p.gog(.06 * k).boy(.10 * k).kaf(.05 * k, 0, .10 * k).kk(-.05, .22, .1, .35); }, 'racon'],
  halay: [0, 1, (p, t) => { const f = t * TAU * .92, a = sn(f), b = Math.max(0, sn(f)), c2 = Math.max(0, -sn(f)), z = Math.abs(sn(f * .5)); p.kok(sn(f * .5) * .10, z * .035, 0).gog(.02, 0, a * .05).kaf(-.05, a * .15, a * .06).bl(.12 + b * .72, .06, .15 + b * 1.05, b * .3).br(.12 + c2 * .30, .06, .15 + c2 * .8, c2 * .3).kl(.55 + z * .22, 1.12, 0, .75).kr(1.0 + z * .30, 1.05, 0, 1.05).ee(0, 0, 0, .75); }, 'gulen'],
  halay_basi: [0, 1, (p, t) => { const f = t * TAU * .92, a = sn(f), b = Math.max(0, sn(f)), c2 = Math.max(0, -sn(f)), z = Math.abs(sn(f * .5)); p.kok(sn(f * .5) * .12, z * .05, 0).gog(-.08, a * .16, a * .08).kaf(-.12, a * .25, a * .08).bl(.12 + b * .85, .08, .15 + b * 1.2, b * .3).br(.12 + c2 * .4, .08, .15 + c2 * .9, c2 * .3).kr(2.65, .35, 0, .45 + sn(f * 2) * .35).er(sn(f * 2) * .7, 0, cs(f * 2) * .6, .85).kl(.6 + z * .2, 1.1, 0, .8); }, 'kahkaha'],
  ciftetelli: [0, 1, (p, t) => { const f = t * TAU * .9; p.kok(sn(f) * .06, Math.abs(cs(f)) * .02, 0).kal(0, sn(f) * .16, sn(f) * .12).bel(0, 0, -sn(f) * .10).gog(-.06, sn(f * .5) * .18, -sn(f) * .08).kaf(-.05, sn(f * .5) * .3, sn(f) * .08).bl(.14, .08, .3 + sn(f) * .2, 0).br(.14, .08, .3 - sn(f) * .2, 0).kl(1.7 + sn(f) * .2, .95, 0, 1.0 + cs(f) * .2).kr(1.7 - sn(f) * .2, .95, 0, 1.0 - cs(f) * .2).ee(0, 0, sn(f * 2) * .4, .45); }, 'gulen'],
  zeybek: [0, 1, (p, t) => { const f = t * 1.5, k = Math.max(0, sn(f)), d = Math.max(0, -sn(f)); p.kok(0, 0, 0).gog(-.10, sn(f * .5) * .25).kaf(-.12, sn(f * .5) * .3).kk(1.45, 1.35, 0, .75 + sn(f) * .12).ee(0, 0, 0, .35).bl(.2 + k * 1.25, .1, .2 + k * 1.1, 0).br(.15 + d * 1.1, .1, .25 + d * 1.9 + k * .35, d * .6); }, 'racon'],
  erik_dali: [0, 1, (p, t) => { const f = t * TAU * 1.05, b = Math.max(0, sn(f)), c2 = Math.max(0, -sn(f)); p.kok(sn(f) * .07, (b + c2) * .04, 0).gog(.03, sn(f) * .22).kaf(0, -sn(f) * .2).bl(.2 + b * .6, .05, .3 + b * 1.1, .2).br(.2 + c2 * .6, .05, .3 + c2 * 1.1, .2).kl(1.2 + sn(f * 2) * .35, .55, 0, 1.5).kr(1.2 - sn(f * 2) * .35, .55, 0, 1.5).ee(0, 0, 0, .3); }, 'kahkaha'],
  robot: [0, 1, (p, t) => { const q = Math.floor(t * 2.6) % 4, a = [0, 1, 0, -1][q]; p.gog(0, a * .3).kaf(0, -a * .5).kl(q % 2 ? 1.5 : 0, .1, 0, 1.55).kr(q % 2 ? 0 : 1.5, .1, 0, 1.55).ee(0, 0, 0, .05).bb(.1, .06, .2, 0); }],
  zafer: [2.8, 0, (p, t) => p.kok(0, Math.abs(sn(t * 7)) * .05, 0).kk(2.75, .45, 0, .35 + sn(t * 9) * .15).ee(0, 0, 0, .95).gog(-.12).kaf(-.22), 'kahkaha'],
  sinav: [0, 1, (p, t) => { const k = sn(t * 3) * .5 + .5; p.yer(0).kok(0, -.50 - k * .20, 0).kal(1.42 + k * .06).kaf(-.5).bb(.05, .05, .02, 1.7).kk(1.52, .32 + k * .3, 0, .1 + k * 1.45).ee(-1.2, 0, 0, .05); }, 'zor'],
  mekik: [0, 1, (p, t) => { const k = sn(t * 2.6) * .5 + .5; p.yer(0).kok(0, -.83, 0).kal(-1.5 + k * .2).bel(k * .55).gog(k * .5).kaf(.2).bb(.75, .08, 1.55, -.2).kk(2.4, .75, .3, 2.2).ee(0, 0, 0, .3); }, 'zor'],
  barfiks: [0, 1, (p, t) => { const k = sn(t * 2.4) * .5 + .5; p.yer(0).kok(0, .42 + k * .42, 0).bb(.1, .03, .45, .5).kk(2.95 - k * .75, .28 + k * .25, 0, .12 + k * 1.75).ee(0, 0, 0, 1).kaf(-.15); }, 'zor'],
  dambil: [0, 0, (p, t) => { const a = sn(t * 3) * .5 + .5; p.kl(.12, .12, .1, .2 + a * 1.9).kr(.12, .12, .1, .2 + (1 - a) * 1.9).ee(0, 0, 0, 1).gog(-.04); }, 'zor'],
  halter: [0, 1, (p, t) => { const k = sn(t * 2.2) * .5 + .5; p.kk(1.5 + k * 1.45, .32, 0, 2.0 - k * 1.7).ee(0, 0, 0, 1).gog(-.08).bb(.12, .16, .25, 0, .3); }, 'zor'],
  bilek: [0, 1, (p, t, c) => p.yer(0).kok(0, -.41, -.05).kal(.12).bel(.15).gog(.2, 0, (c.bilek || 0) * .12).bb(1.42, .16, 1.42, 0).kr(1.0, .10, (c.bilek || 0) * .9, 1.35).er(0, 0, 0, 1).kl(.75, .1, .5, 1.2), 'zor'],
  tavla: [0, 1, (p, t) => { const k = Math.max(0, sn(t * 1.3)); p.yer(0).kok(0, -.41, -.05).kal(.1).gog(.18).kaf(.28).bb(1.42, .16, 1.42, 0).kr(.85 + k * .35, .05, .2, .85 - k * .3).er(0, 0, sn(t * 12) * .3 * k, .7).kl(.7, .1, .5, 1.1); }, 'dusun'],
  doner_kes: [0, 1, (p, t, c) => { const k = c.kes ?? (sn(t * 4) * .5 + .5); p.gog(.08, .1).kr(1.75 - k * .75, .12, .1, .75).er(-.2, 0, 0, 1).kl(1.0, .22, .2, 1.05).kaf(.05).bb(.08, .10, .15, 0, .2); }],
  tepsi: [0, 0, (p, t) => p.kl(.95, .62, -.2, 2.2, 1.2).el(-.9, 0, 0, .1).kr(.1, .12, .1, .3).gog(-.05)],
  kasa_tasi: [0, 0, (p, t) => p.kk(.85, .10, .1, .95, .8).ee(0, 0, 0, .5).gog(-.12).bel(-.05)],
  it: [0, 1, (p, t, c) => { const f = (c.f || 0), l = bacakAdim(f, .5, .9), r = bacakAdim(f + PI, .5, .9); p.kal(.35).bel(.22).gog(.22).kaf(-.55).kk(1.95, .16, 0, .32).ee(-1.0, 0, 0, .05).bl(l[0] - .12, .04, l[1] + .25, l[2] + .15).br(r[0] - .12, .04, r[1] + .25, r[2] + .15); }, 'zor'],
  kaput: [0, 1, (p, t) => p.kal(.3).bel(.35).gog(.28).kaf(.1, sn(t) * .2).bb(.32, .1, .1, 0).kl(1.35, .22, 0, .5).kr(1.25 + sn(t * 5) * .15, .15, 0, .7 + sn(t * 5) * .2).ee(0, 0, 0, .7), 'dusun'],
  yika: [0, 1, (p, t) => { const a = t * 6; p.bel(.12).gog(.14).kr(1.35 + sn(a) * .35, .25 + cs(a) * .35, 0, .45).er(-.7, 0, 0, .05).kl(.35, .2, .1, .7).bb(.14, .1, .25, 0); }],
  supur: [0, 1, (p, t) => { const s = sn(t * 3); p.bel(.15, s * .15).gog(.16, s * .22).kaf(.2).kl(.85, .08, .35, .85).kr(.55 + s * .15, .10, .45, .75).ee(0, 0, 0, .9).bb(.1, .1, .18, 0, .2); }],
  sut: [.75, 1, (p, t) => { const g = _t(t, 0, .22) - _t(t, .22, .36), v = _t(t, .24, .38) - _t(t, .52, .75); p.gog(-.12 * g + .12 * v, -.3 * g + .3 * v).br(-.75 * g + 1.25 * v, .06, 1.25 * g + .1, .55 * v).bl(.12, .08, .28, 0).kl(.2 + .8 * g, .75, 0, .3).kr(-.5 * v + .1, .55, 0, .3).ee(0, 0, 0, .2); }, 'zor'],
  basket: [1, 1, (p, t) => { const k = _t(t, 0, .4), s = _t(t, .4, .6); p.kok(0, s * (1 - _t(t, .7, 1)) * .22, 0).bb(.5 * k * (1 - s) + .05, .08, .95 * k * (1 - s) + .1, .5 * s).kk(1.9 * k + .7 * s, .12, .2, 1.75 * k - 1.45 * s + .1).ee(-.6 * k + 1.2 * s, 0, 0, .15); }],
  dus_yere: [1.6, 1, (p, t) => { const k = _t(t, .1, .55); p.yer(1 - k).kok(0, -.80 * k, -.35 * k).kal(-1.45 * k).gog(.12 * k).kaf(.35 * k).bl(.55 * k + sn(t * 14) * .4 * (1 - k), .3 * k + .05, .5 * k + .2, 0).br(1.0 * k, .3 * k + .05, .7 * k + .2, 0).kl(1.0 + sn(t * 16) * .8 * (1 - k), 1.2, 0, .4).kr(1.0 - sn(t * 16) * .8 * (1 - k), 1.2, 0, .4).ee(0, 0, 0, .1); }, 'saskin'],
  yerde: [0, 1, (p, t) => p.yer(0).kok(0, -.80, -.35).kal(-1.45).gog(.12).kaf(.25, sn(t * 2) * .4).bl(.55, .3, .7, 0).br(1.0, .3, .9, 0).kk(.4, 1.1, 0, .4).ee(0, 0, 0, .1), 'uzgun'],
  kalk: [1.2, 1, (p, t) => { const k = 1 - _t(t, .1, 1.1); p.yer(1 - k).kok(0, -.80 * k, -.35 * k).kal(-1.1 * k).bel(.5 * k).gog(.4 * k).bl(1.7 * k, .2 * k + .04, 1.9 * k, 0).br(1.2 * k, .2 * k + .04, 1.6 * k, 0).kk(-.6 * k, .4 * k + .1, 0, .4); }, 'zor'],
  uyu: [0, 1, (p, t) => p.yer(0).kok(0, -.78, 0).kal(-1.5 + sn(t * 1.1) * .01).kaf(.05, .5).bb(.1, .08, .15, .6).kl(.3, .25, .9, 1.3).kr(2.5, .7, .4, 1.9), 'uyku'],
  yaslan: [0, 1, (p, t) => p.kok(0, 0, -.02).kal(-.16).bel(.02).gog(.05).boy(.04).kaf(.03 + sn(t * .5) * .04, sn(t * .33) * .4).bl(.42, .06, .12, 0, .2).br(.50, -.10, .2, .1, .1).kl(.68, .02, .95, 1.62).kr(.60, .02, .95, 1.70).ee(0, 0, 0, .35), 'havali'],
  sarki: [0, 0, (p, t) => { const s = sn(t * 2.4); p.kr(1.12, .16, .4, 2.05).er(0, 0, 0, .95).kl(.7 + s * .5, .75, 0, .5).el(0, 0, 0, .15).gog(-.08, s * .1).kaf(-.12, s * .15, s * .1); }, 'bagir'],
  davul: [0, 0, (p, t) => { const f = t * TAU * .92; p.kr(.85, .55, .2, 1.1 + Math.max(0, sn(f)) * .7).kl(.72, .35, .3, 1.35 + Math.max(0, sn(f * 2)) * .35).ee(0, 0, 0, .95).gog(-.08, sn(f) * .1).kaf(0, sn(f) * .2); }, 'gulen'],
  zurna: [0, 0, (p, t) => { const f = t * TAU * .92; p.kl(1.25, .05, .6, 1.55).kr(1.05, .05, .6, 1.55).ee(0, 0, sn(t * 22) * .1, .6).gog(-.10 + sn(f) * .06).kaf(-.22 + sn(f) * .12, sn(f * .5) * .3); }, 'zurna'],
  okey: [0, 1, (p, t) => p.yer(0).kok(0, -.41, -.05).kal(.1).gog(.16).kaf(.25, sn(t * .4) * .3).bb(1.42, .16, 1.42, 0).kk(.95, .05, .35, .9).ee(0, 0, sn(t * 6) * .2, .6), 'dusun'],
  korna: [.8, 0, (p, t) => p.kr(1.4, 0, .1, .15).er(-.8, 0, 0, .05), 'sinirli'],
  firlat: [.8, 0, (p, t) => { const g = _t(t, 0, .25) - _t(t, .25, .4), v = _t(t, .25, .4) - _t(t, .5, .8); p.kr(2.6 * g + 1.6 * v, .3, 0, 1.8 * g + .1).gog(-.12 * g + .2 * v, -.3 * g + .35 * v); }],
  cicek: [0, 0, (p, t) => p.kr(1.05, .02, .3, .95).er(0, 0, 0, .8).kl(-.35, .15, -.6, .8).gog(.05).kaf(.05, 0, .1), 'gulen'],
  sus: [1.8, 0, (p, t) => { const k = _t(t, 0, .3) - _t(t, 1.4, 1.8); p.kr(1.25 * k, .05, .58 * k, 2.25 * k + .1).er(0, 0, 0, .6).kaf(.04, 0, 0); }, 'racon']
};
const YUZ = { // [çene, kapak, kaşL, kaşR, ağızL, ağızR]
  notr: [0, 0, 0, 0, 0, 0], gulen: [.12, .12, .35, .35, 1, 1], kahkaha: [.85, .45, .6, .6, 1.2, 1.2], havali: [0, .22, -.3, .9, .15, .75], racon: [0, .25, -.9, -.6, -.35, .1], sinirli: [.15, .1, -1, -1, -.7, -.7], bagir: [1, .05, -.8, -.8, -.2, -.2], uzgun: [.1, .35, .9, .9, -1, -1], saskin: [.7, -.25, 1.2, 1.2, -.1, -.1], dusun: [0, .2, .5, -.5, -.3, .1], esne: [1.2, .9, .6, .6, -.3, -.3], zor: [.35, .55, -.7, -.7, -.5, -.5], uyku: [.18, 1, 0, 0, 0, 0], zurna: [.1, .3, .4, .4, -.5, -.5], konus: [.0, .05, .2, .2, .2, .2], cigne: [0, .1, .1, .1, .1, .1] };
const _q = new T.Quaternion(), _q2 = new T.Quaternion(), _e = new T.Euler(), _v = V3(), _v2 = V3(), EX = V3(1, 0, 0), EZ = V3(0, 0, 1), EY = V3(0, 1, 0);
class Insan {
  constructor(S, dusuk) {
    this.S = S; this.dusuk = dusuk; const g = this.g = new T.Group(), K = this.k = INS.adlar.map((a, i) => { const b = new T.Bone(); b.name = a; return b; }); INS.adlar.forEach((a, i) => { const u = BAGLI[a], p = INS.yer[i]; if (u) { const j = KM[u]; K[j].add(K[i]); K[i].position.copy(p).sub(INS.yer[j]); } else K[i].position.copy(p); K[i].userData.p = K[i].position.clone(); });
    this.sk = new T.Skeleton(K, INS.ters); this.m = new T.SkinnedMesh(INS.geo(S, dusuk), INS.malz()); this.m.add(K[0]); this.m.bind(this.sk, new T.Matrix4()); this.m.boundingSphere = new T.Sphere(V3(0, .9, 0), 1.5); this.m.castShadow = this.m.receiveShadow = true; g.add(this.m);
    this.p = new Poz().sil(); this.a = new Poz().sil(); this.c = new Float32Array(PN); this.c[54] = 1; this.h = Math.random() * 9; this.t = this.h * 3; this.f = 0; this.v = 0; this.ak = null; this.aw = 0; this.at = 0; this.ifade = 'notr'; this.konus = 0; this.kir = 2; this.bak = null; this.bx = this.by = 0; this.olcek(); this.yuzV = new Float32Array(6);
  }
  olcek() { const b = this.S.boy || 1; this.m.scale.set(ara(1, b, .6) * (1 + (this.S.kilo || 0) * .05), b, ara(1, b, .6) * (1 + (this.S.kilo || 0) * .06)); }
  giydir(S) { this.S = S || this.S; const e = this.m.geometry; this.m.geometry = INS.geo(this.S, this.dusuk); e.dispose(); this.olcek(); }
  sil() { this.m.geometry.dispose(); this.sk.dispose(); this.g.removeFromParent(); }
  oyna(ad, o = {}) { if (!ANIM[ad]) { console.warn('anim yok', ad); return; } if (this.ak === ad && !ANIM[ad][0] && !o.bas) { this.akO = o; return; } this.ak = ad; this.at = 0; this.akO = o; this.akBit = 0; }
  dur(ad) { if (!ad || this.ak === ad) this.akBit = 1; }
  // eşya tutturma
  tut(el, m) { const b = this.k[KM[el || 'elR']]; if (this.esya && this.esya[el]) this.esya[el].removeFromParent(); this.esya = this.esya || {}; this.esya[el] = m || null; if (m) b.add(m); }
  gunc(dt, v = 0, stil) {
    this.t += dt; const t = this.t, Y = YURUYUS[stil || this.S.yuru || 'normal'] || YURUYUS.normal, p = this.p.sil(), c = this.c, V = p.v; this.v = yak(this.v, v, 12, dt); const hz = this.v;
    if (hz > .12) { const kos = yum(2.1, 3.6, hz), A = (kis(.20 + .165 * hz, 0, .5) * (1 - kos) + kis(.48 + .045 * hz, 0, .86) * kos) * Y[0]; this.f = (this.f + dt * hz / (this.S.boy || 1) / (3.38 * sn(A) * ara(1, 1.55, kos)) * TAU) % TAU; }
    temel(p, t, Y, this.h); const w = kis(hz / .55, 0, 1); if (w > .01) { const a = this.a.sil(); yurur(a, this.f, Math.max(hz, .3), Y, t); for (let i = 0; i < PN; i++) V[i] += (a.v[i] - V[i]) * w; } if (hz > .1) { V[16] += 0; }
    let yz = YUZ[this.ifade] || YUZ.notr;
    if (this.ak) { const A = ANIM[this.ak], o = this.akO || {}; this.at += dt * (o.hiz || 1); if (A[0] && this.at > A[0] && !o.dongu) this.akBit = 1; this.aw = yak(this.aw, this.akBit ? 0 : 1, this.akBit ? 7 : 9, dt); const a = this.a.sil(); a.v.set(V.subarray(0, 48)); o.h = this.h; o.f = this.f; A[2](a, A[0] && o.dongu ? this.at % A[0] : A[0] ? Math.min(this.at, A[0]) : this.at + this.h, o); const s = this.aw, alt = A[1] ? 1 : 0; for (let i = 0; i < PN; i++) { const altM = i < 6 || i >= 38 && i < 48 || i === 54; V[i] += (a.v[i] - V[i]) * s * (altM && !alt ? 0 : 1); } if (A[3] && !this.akBit) yz = YUZ[A[3]] || yz; const ko = A[3] === 'konus'; if (ko) this.konus = Math.max(this.konus, .1); if (A[3] === 'cigne') this.cig = 1; else this.cig = 0; if (this.akBit && this.aw < .02) { const bt = o.bitti; this.ak = null; this.aw = 0; if (bt) bt(); } } else this.cig = 0;
    // yüz
    const F = this.yuzV; for (let i = 0; i < 6; i++) F[i] = yak(F[i], yz[i], 9, dt); if (this.konus > 0) this.konus -= dt; const kn = this.konus > 0 ? Math.max(0, sn(t * 13) * .4 + sn(t * 21.3) * .3 + .2) : this.cig ? Math.max(0, sn(t * 9)) * .35 : 0; this.kir -= dt; if (this.kir < -.13) this.kir = 1.4 + Math.random() * 4; const kap = this.kir < 0 ? sn(kis(-this.kir / .13, 0, 1) * PI) : 0;
    V[48] = F[0] + kn; V[49] = Math.max(F[1], kap); V[50] = F[2]; V[51] = F[3]; V[52] = F[4]; V[53] = F[5];
    // bakış
    let hx = 0, hy = 0; if (this.bak) { this.m.updateWorldMatrix(true, false); _v.copy(this.bak); this.g.worldToLocal(_v); const e = 1.6 * (this.S.boy || 1); const a = Math.atan2(_v.x, _v.z), d = Math.hypot(_v.x, _v.z); if (Math.abs(a) < 1.7) { hx = kis(a, -1.05, 1.05); hy = kis(Math.atan2(e - _v.y, Math.max(d, .3)), -.5, .5); } } this.bx = yak(this.bx, hx, 5, dt); this.by = yak(this.by, hy, 5, dt); if (this.bak) { V[16] = V[16] * .3 + this.bx * .62; V[13] += this.bx * .28; V[15] = V[15] * .6 + this.by * .7; }
    if (this.kafaEk) { V[16] += this.kafaEk[0]; V[15] += this.kafaEk[1]; }
    const y = 1 - Math.exp(-(this.ak ? 13 : 22) * dt); for (let i = 0; i < PN; i++) c[i] += (V[i] - c[i]) * (i === 49 || i === 48 ? 1 - Math.exp(-40 * dt) : y); this.uygula();
  }
  uygula() {
    const c = this.c, K = this.k, e = (ad, i) => K[KM[ad]].quaternion.setFromEuler(_e.set(c[i], c[i + 1], c[i + 2], 'YXZ')); e('kalca', 3); e('bel', 6); e('gogus', 9); e('boyun', 12); e('kafa', 15);
    for (const s of [1, -1]) { const L = s > 0 ? 'L' : 'R', o = s > 0 ? 18 : 28; _v.set(KD.x * s, KD.y, 0); const q = K[KM['kol' + L]].quaternion; q.setFromAxisAngle(EX, -c[o]); q.multiply(_q.setFromAxisAngle(EZ, s * (c[o + 1] - .665))); q.multiply(_q.setFromAxisAngle(_v, s * c[o + 2])); // dirsek
      _v.set(-KD.y * -1, 0, 0); _v.set(KD.y * 1, -KD.x * s * 1, 0).normalize(); const d = K[KM['dirsek' + L]].quaternion; d.setFromAxisAngle(_v, c[o + 3]); _v2.set(KD2.x * s, KD2.y, KD2.z); d.multiply(_q.setFromAxisAngle(_v2, -s * c[o + 4])); K[KM['el' + L]].quaternion.setFromEuler(_e.set(c[o + 6], c[o + 7] * s, c[o + 8] * s, 'XYZ')); _v2.set(KD2.y, -KD2.x * s, 0).normalize(); _v2.set(0, 0, 1).cross(_v.set(KD2.x * s, KD2.y, KD2.z)).normalize(); // parmaklar avuç içine
      K[KM['parmak' + L]].quaternion.setFromAxisAngle(EZ, -s * c[o + 9] * 1.15);
      const b = s > 0 ? 38 : 43, l = K[KM['bacak' + L]].quaternion; l.setFromAxisAngle(EX, -c[b]); l.multiply(_q.setFromAxisAngle(EZ, s * c[b + 1])); l.multiply(_q.setFromAxisAngle(EY, s * c[b + 2])); K[KM['diz' + L]].quaternion.setFromAxisAngle(EX, c[b + 3]); K[KM['ayak' + L]].quaternion.setFromAxisAngle(EX, c[b + 4] - (-c[b] + c[b + 3]) - c[3]); }
    // ayaklar yere bassın
    let dip = 1e9; for (const b of [38, 43]) { const a = c[b] - c[3], s2 = a - c[b + 3], p = c[b + 4], y = -.43 * cs(a) * cs(c[b + 1]) - .415 * cs(s2) + Math.min(-.085 * cs(p) - .15 * sn(p), -.085 * cs(p) + .06 * sn(p)); if (y < dip) dip = y; } const ot = -dip - .93; const r = K[0]; r.position.copy(r.userData.p); r.position.x += c[0]; r.position.y += c[1] + ot * c[54]; r.position.z += c[2];
    K[KM.cene].quaternion.setFromAxisAngle(EX, kis(c[48], 0, 1.3) * .24); K[KM.kapak].quaternion.setFromAxisAngle(EX, kis(c[49], -.4, 1) * .62); for (const [a, i, s] of [['kasL', 50, 1], ['kasR', 51, -1]]) { const b = K[KM[a]]; b.position.copy(b.userData.p); b.position.y += c[i] * .0055; b.position.x -= s * Math.max(0, -c[i]) * .003; b.quaternion.setFromAxisAngle(EZ, s * Math.min(0, c[i]) * -.22); } for (const [a, i, s] of [['agizL', 52, 1], ['agizR', 53, -1]]) { const b = K[KM[a]]; b.position.copy(b.userData.p); b.position.y += c[i] * .0062; b.position.x += s * Math.max(0, c[i]) * .0045; b.position.z -= Math.max(0, c[i]) * .002; }
    const gx = kis(this.bx * .3 + sn(this.t * .7 + this.h) * .08, -.35, .35), gy = kis(this.by * .3, -.2, .2); K[KM.gozL].quaternion.setFromEuler(_e.set(gy, gx, 0)); K[KM.gozR].quaternion.copy(K[KM.gozL].quaternion);
  }
}
