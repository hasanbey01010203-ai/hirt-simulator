// ---------- Birlikte oynama: site kökündeki /online.js oda sistemi ----------
const ONL = {
  s: null, v: V3(), n: x => Math.round(x * 100) / 100,
  kur() {
    if (!window.KryzeOnline) return; const n = this.n; this.s = KryzeOnline.kur({
      oyun: 'hirt', ad: () => D.ad, yer: 'left:calc(14px + env(safe-area-inset-left));top:46%', sozler: ['Selamün aleyküm!', 'Naber hırt?', 'Atla, bir tur atalım', 'Yarışalım mı?', 'Çay benden', 'Bekle geliyorum', 'Karizmayı çizdirme', 'Eyvallah', 'Hadi kaçtım'],
      once: () => { GIR.birak(); for (const k in GIR.t) GIR.t[k] = 0; },
      gorunus: () => { const S = tamS(), a = OY.ar; return { S, a: a ? [a.id, a.mod, a.plaka] : null }; },
      durum: () => { if (!['oyun', 'sohbet', 'panel', 'mini', 'duraklat'].includes(MOD.ad)) return null; const a = OY.ar, ic = IC.ak ? 1 : 0; return a ? [n(a.x), n(a.y), n(a.z), n(a.a), n(a.v), 1, n(a.dirk), a.far ? 1 : 0, a.fre > .05 ? 1 : 0, ic] : [n(OY.x), n(OY.y), n(OY.z), n(OY.a), n(OY.hiz), 0, OY.cok ? 1 : 0, OY.yer ? 0 : 1, 0, ic]; },
      ciz: (k, dt, yas) => this.ciz(k, dt, yas),
      sil: k => { if (k.o) { k.o.g.removeFromParent(); k.o = null; } if (k.i) { k.i.sil(); k.i = null; } },
      ekran: k => { if (!k.i || k.gz) return null; const v = this.v.set(k.x, k.y + (k.o ? 1.9 : 2.05), k.z), d = v.distanceTo(GX.cam.position); v.project(GX.cam); return v.z > 1 || d > 90 || MOD.ad !== 'oyun' ? null : [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; },
    }); this.s.goster(0);
  },
  // başkasından gelen görünüşe güvenilmez: yalnız bilinen alanlar, bilinen türde alınır
  gor(g) { const S = tamS(), y = g && typeof g.S === 'object' && g.S || {}, al = (a, b) => { for (const k in a) { const p = a[k], q = b[k]; if (q === undefined) continue; if (p && typeof p === 'object' && !Array.isArray(p)) { if (q && typeof q === 'object') al(p, q); else if (q === null) a[k] = null; } else if (typeof q === typeof p && (typeof q !== 'number' || Number.isFinite(q) && Math.abs(q) < 1e6) && (typeof q !== 'string' || /^[#\wğüşıöç -]{0,24}$/i.test(q))) a[k] = q; } }; al(S, y); S.boy = kis(+S.boy || 1, .85, 1.15); S.kilo = kis(+S.kilo || 0, -2, 3); return S; },
  mod(m, id) { const o = {}; if (m && typeof m === 'object') for (const k in MODLAR) { const v = m[k]; if (typeof v === 'number' && Number.isInteger(v) && v >= 0 && v <= 3) o[k] = v; else if (typeof v === 'string' && (k === 'jant' ? /^[dabc]$/ : /^#[0-9a-f]{6}$/i).test(v)) o[k] = v; } if (m && /^#[0-9a-f]{6}$/i.test(m.r)) o.r = m.r; if (m && CAMYAZI.includes(m.yazi)) o.yazi = m.yazi; else delete o.yazi; o.mat = m && m.mat ? 1 : 0; return o; },
  ciz(k, dt, yas) {
    let [x, y, z, a, v, ar, b, c, fr, ic] = k.s; if (!k.i) { try { k.i = new Insan(this.gor(k.g), GX.q < 2); } catch (e) { k.i = new Insan(tamS(), 1); } GX.sc.add(k.i.g); k.x = x; k.y = y; k.z = z; k.a = a; } else if (k.yeni) { try { k.i.giydir(this.gor(k.g)); } catch (e) { console.warn(e); } k.oa = null; }
    const id = ar && k.g && k.g.a && ARABA[k.g.a[0]] ? k.g.a[0] : ''; if (id !== (k.oa || '')) { if (k.o) { GX.sc.add(k.i.g); k.i.g.scale.setScalar(1); k.o.g.removeFromParent(); k.o = null; k.i.ak = null; } k.oa = id; if (id) { const o = k.o = new Araba(id, { mod: this.mod(k.g.a[1], id) }), p = o.S.otur; GX.sc.add(o.g); o.koy(x, z, a); o.gv.add(k.i.g); k.i.g.position.set(p[1], p[2] - .965, p[0]); k.i.g.rotation.set(0, 0, 0); k.i.g.scale.setScalar(.94); k.i.oyna(o.S.moto ? 'motor' : 'direksiyon', { bas: 1 }); } }
    v = kis(v, -30, 90); const il = Math.min(yas, .25) * v, tx = x + sn(a) * il, tz = z + cs(a) * il; if (Math.hypot(tx - k.x, tz - k.z) > 18) { k.x = x; k.z = z; k.y = y; } const h = k.o ? 9 : 12; k.x = yak(k.x, tx, h, dt); k.z = yak(k.z, tz, h, dt); k.y = yak(k.y, y, 12, dt); k.a = acyak(k.a, a, 10, dt);
    // farklı yerdeyse (biri dükkânda, biri sokakta) görünmez
    k.gz = !!ic !== !!IC.ak; const G = k.o ? k.o.g : k.i.g; G.visible = !k.gz && Math.hypot(k.x - GX.cam.position.x, k.z - GX.cam.position.z) < GX.K.uzak;
    if (k.o) { const o = k.o; k.i.g.visible = true; o.x = k.x; o.z = k.z; o.a = k.a; o.v = v; o.dirk = yak(o.dirk, kis(b, -1, 1), 8, dt); o.far = c; o.fre = fr; o.calis = 1; if (G.visible) o.yaz(dt); k.i.gunc(dt, 0); } else { k.i.g.position.set(k.x, k.y, k.z); k.i.g.rotation.set(0, k.a, 0); if (b && k.i.ak !== 'comel') k.i.oyna('comel'); else if (!b && k.i.ak === 'comel') k.i.dur(); if (c && k.i.ak !== 'dusus') k.i.oyna('dusus'); else if (!c && k.i.ak === 'dusus') k.i.dur(); if (G.visible) k.i.gunc(dt, v); }
  },
  gunc(dt) { if (!this.s) return; this.s.goster(MOD.ad === 'oyun' || MOD.ad === 'duraklat'); this.s.kare(dt); }
};
// oyun içi TL puan mağazası (/site/oyun-magaza.js)
const dukkanKur = () => { window.KRYZE_DUKKAN = {
  kayit: () => D, acik: () => MOD.ad === 'oyun' && !IC.ak, yer: () => innerHeight < 560 ? 'right:calc(14px + env(safe-area-inset-right));top:calc(188px + env(safe-area-inset-top))' : 'left:calc(14px + env(safe-area-inset-left));top:calc(46% + 48px)', once: () => { GIR.birak(); for (const k in GIR.t) GIR.t[k] = 0; },
  bitti(id) { if (id === 'para') ARA.uc('Para cebinde', 'para'); for (const q of D.arb) if (!q.o) { GARAJ.canli(q); D.arSec = D.arb.indexOf(q); say('araba'); ARA.bildir(ARABA[q.id].ad + ' geldi', 'Yakındaki park yerinde seni bekliyor.'); } if (id === 'kgiy') OY.yenile(); SES.cal('basari'); KAYIT.yaz(KAYIT.yuva, 1); },
}; };
