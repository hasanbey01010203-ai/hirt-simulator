#!/bin/sh
# Kaynakları birleştirir: src/*.js -> oyun.js, src/head.html -> index.html
set -e
cd "$(dirname "$0")"
OUT=${OUT:-.}
{
  printf 'window.hirtBasla = function () {\n'
  cat src/[0-9]*.js
  [ -n "$DEBUG" ] && printf '\nwindow.__d = { ONL, Araba, MODLAR, GX, KAM, W, H, OY, ARA, IC, NPCS, TRF, SOHBET, DUELLO, MINI, IS, GARAJ, YARIS, TEL, FOTO, GOREV, ANA, YAN, BASARIM, MENU, SINEMA, SES, GUN, KAYIT, GIR, ETK, U, MOD, AYAR, TANE, YARAT, GARD, DUK, EV, OTO, ANLIK, stat, para, tec, adim, FX, HAR, ANIM, INS, H, OLAY, BALON, ARABA, CGM, TIC, TEZ, MALLAR, ALICI, M_, IX, IZ, V3, get D() { return D; } };\n'
  printf '\n};\n'
} > "$OUT/oyun.js"
{
  cat src/head.html
  cat <<'H'
<script src="oyun.js?v=7aec1fa"></script>
<script>
{ // WebGL 2 varsa yeni çizim motoru, yoksa eski cihazlar için WebGL 1 motoru
  let g2 = null; try { g2 = document.createElement('canvas').getContext('webgl2'); const k = g2 && g2.getExtension('WEBGL_lose_context'); if (k) k.loseContext(); } catch (e) {}
  if (location.hash === '#eski') g2 = null;
  const s = document.createElement('script'); s.src = g2 ? 'vendor/three.js' : 'vendor/three-eski.js';
  s.onload = () => hirtBasla(); s.onerror = () => { document.getElementById('yuk-s').textContent = 'Çizim motoru yüklenemedi. Sayfayı yenile.'; };
  document.body.append(s);
}
</script>
</body>
</html>
H
} > "$OUT/index.html"
echo "derlendi: $(wc -c < "$OUT/oyun.js") bayt"
