# Semaglutid FAERS · 5 × 3 iç içe çapraz doğrulama

Beş model aynı eğitim ve test ayrımında ülke bilgisiyle (D1) ve ülke bilgisi olmadan (D2) karşılaştırılır. Ülkeye göre gruplandırılmış D3 ayrı bir incelemedir. Eğitim kodu D3 sonuçlarını önceki çalıştırmadan okur. Tahmin hedefi bildirimde kayıtlı ciddiyet etiketidir.

## Kurulum

Windows ve Python 3.12 kullanın. Bu klasörde `py -3.12 -m venv .venv` ardından `.venv\Scripts\python.exe -m pip install -r Bilimsel_Revizyon/Final_20261116/requirements.txt` komutlarını çalıştırın.

## Özel dosya bağımlılıkları

Bu dizin araştırma kodunu içerir. Yalnızca depoyu indirerek eğitim veya makale kontrolü yapılamaz. Hazırlanmış veri, tahminler, model dosyaları ve makaleler özel çalışma dizininde tutulur. Bu dosyaları herkese açık bir depoya eklemeyin.

- Eğitim için Bilimsel_Revizyon/Final_20261116 altında semaglutide_FAERS_cleaned.csv ve sonuclar/tum_test_tahminleri.csv, KUBFD altında v12 pilotunun Sonuc.csv ile biten çıktısı gerekir. İlk temiz veri sürümünün dosya özeti ve kayıt sırası kontrol edilir.
- KUBFD altındaki v13 dizininde Deney.py ile biten dosya ana eğitim kodudur. Ayrı bir çalışma kopyasında ilk kez çalıştırırken `--freeze` ile planı kaydedin. Ardından aynı komutu bu seçenek olmadan çalıştırın. SQLite kaydı varsa tamamlanan işleri atlar. Özgün deney dizininin üzerine yazmayın.
- Sonuclari_Ac.cmd v20 kontrolünü çalıştırır. Özel paketteki v13 eğitimleri ve test tahminleri, v15 skorları, v16 duyarlılık dosyası, v16–v19 Word belgeleri ve temiz veri gerekir. Eğitim başlatmaz.

## Komutlar

Özel girişleri ayrı bir çalışma kopyasına yerleştirin. Aşağıdaki PowerShell komutlarını `egitim-ve-kontrol` içinde çalıştırın. İlk iki komut hazırlığı doğrular. Son komut eğitimi başlatır.

```powershell
$betik = (Get-Item "KUBFD/*v13*/*_Deney.py").FullName
.\.venv\Scripts\python.exe $betik --freeze
.\.venv\Scripts\python.exe $betik
```

Kod ve ortam doğrulaması nedeniyle özgün arşivdeki Sabit.json ve SQLite kaydını yeni eğitime taşımayın. Yeniden başlatmak için aynı kopyada yalnızca son komutu tekrarlayın. Eğitim ve kontrol betiklerinde Python'un doğrulamalarını devre dışı bırakan `-O` seçeneğini kullanmayın.

Kontrol için özel çalışma arşivinin bir kopyasındaki dosya düzenini koruyun. Buradaki kontrol kodu yerel belgeleri ve deney kayıtlarını karşılaştırır. Çıktıları internete göndermez.
