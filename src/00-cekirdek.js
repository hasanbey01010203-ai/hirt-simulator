'use strict';
const T = THREE, $ = s => document.querySelector(s), PI = Math.PI, TAU = PI * 2;
const kis = (x, a, b) => x < a ? a : x > b ? b : x, ara = (a, b, t) => a + (b - a) * t, yum = (a, b, x) => { x = kis((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const yak = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), acif = a => { a = (a + PI) % TAU; if (a < 0) a += TAU; return a - PI; };
const acyak = (a, b, k, dt) => a + acif(b - a) * (1 - Math.exp(-k * dt));
function Rst(s) { s = s >>> 0; const f = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; f.a = (a, b) => a + (b - a) * f(); f.i = n => Math.floor(f() * n); f.s = L => L[Math.floor(f() * L.length)]; return f; }
const zar = Rst((Date.now() ^ 0x5bd1e995) >>> 0), sec = L => L[Math.floor(Math.random() * L.length)], sans = p => Math.random() < p;
const kar = L => { L = L.slice(); for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [L[i], L[j]] = [L[j], L[i]]; } return L; };
const TL = n => (n < 0 ? '-' : '') + '₺' + Math.abs(Math.round(n)).toLocaleString('tr-TR'), SAAT = d => String(Math.floor(d / 60) % 24).padStart(2, '0') + ':' + String(Math.floor(d % 60)).padStart(2, '0');
const kac = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const E = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; };
const CIHAZ = window.KRYZE_C, MOBIL = CIHAZ ? CIHAZ.cihaz === 'mobil' : matchMedia('(pointer:coarse)').matches && !matchMedia('(pointer:fine)').matches, AZ_HAREKET = matchMedia('(prefers-reduced-motion:reduce)').matches;
const V3 = (x, y, z) => new T.Vector3(x, y, z), COL = (h, g, b) => g === undefined ? new T.Color(h) : new T.Color().setRGB(h, g, b, T.LinearSRGBColorSpace);
// Olay veriyolu: görev, başarım ve sistemler birbirini buradan duyar
const OLAY = { d: {}, on(a, f) { (this.d[a] = this.d[a] || []).push(f); }, ver(a, v) { for (const f of this.d[a] || []) try { f(v); } catch (e) { console.error(a, e); } for (const f of this.d['*'] || []) f(a, v); } };
// Varlık yükleyici
const VAR = {
  tex: {}, async ikili(u) { await new Promise((ok, no) => { const e = document.createElement('script'); e.src = 'varlik/' + u + '.js'; e.onload = ok; e.onerror = () => no(Error(u + ' yüklenemedi')); document.head.append(e); }); const P = window.VARLIK[u]; delete window.VARLIK[u]; let by = 0; for (const q of P) by += q.length / 4 * 3 - (q.endsWith('==') ? 2 : q.endsWith('=') ? 1 : 0); const B = new Uint8Array(by); let k = 0; for (const q of P) { const t = atob(q); for (let i = 0; i < t.length; i++) B[k++] = t.charCodeAt(i); } const b = B.buffer, n = new DataView(b).getUint32(0, true); return { j: JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), b, o: 4 + n }; },
  doku(ad, srgb) { return new Promise((ok, no) => new T.TextureLoader().load('varlik/' + ad + '.webp', t => { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = T.SRGBColorSpace; this.tex[ad] = t; ok(t); }, undefined, () => no(Error(ad)))); },
  async yukle(ilerle) {
    const D = ['siva', 'asfalt', 'parke', 'kaldirim', 'kiremit', 'ahsap', 'cim', 'beton', 'sac', 'su']; let n = 0; const top = D.length * 2 + 4, ad = p => p.then(r => { ilerle(++n / top); return r; });
    const [ins, ara] = await Promise.all([ad(this.ikili('insan')), ad(this.ikili('araba')), ad(this.doku('yaprak', 1)), ad(this.doku('cam_dal', 1)), ...D.map(d => ad(this.doku(d, 1))), ...D.map(d => ad(this.doku(d + '_n')))]);
    this.ins = ins; this.ara = ara;
  }
};
