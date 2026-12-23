# Hırt Simülatör

**Karizma doğuştan, rezillik sonradan.** Yapımcı: Hasan Çiçek

Tarayıcıda çalışan, Türkçe, tek kişilik, üç boyutlu açık dünya mahalle oyunu. Fırtına Mahallesi'nde karakterini oluşturur, Cihangir Abi’den toptan mal alıp CG motorla taşır, dükkânlara ve pazarda satar, araba modifiye eder, işlerde çalışır ve mahallenin efsanesi olmaya uğraşırsın.

- 18 ana görev, 20 yan görev, 3 farklı son
- Gece gündüz, yağmur ve sis; girilebilen dükkânlar
- Araba satın alma, modifiye ve sokak yarışı
- Telefon ve Hırtgram, tavla, okey, langırt, penaltı, halay, bilek güreşi
- Bilgisayarda klavye ve fare, telefonda dokunmatik

## Çalıştırma

```
python3 -m http.server 8000
```

Sonra tarayıcıda `http://localhost:8000` aç. Dosyaya çift tıklayarak açınca oyun yüklenmez.

## Klasörler

- `src/` oyunun kaynak kodu; `./build.sh` bunlardan `oyun.js` ve `index.html` dosyalarını üretir
- `varlik/` dokular ve modeller
- `blender/` modelleri üreten Blender betikleri
- `vendor/` [three.js](https://threejs.org) (MIT)
