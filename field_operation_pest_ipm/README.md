# Field Operation Pest IPM

> Haşere kontrol servisleri için entegre zararlı yönetimi (IPM) izleme katmanı.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.0.0`

## 1. Genel Bakış

`field_operation_pest` modülünün servis odaklı pest kayıtlarının yanında,
saha izleme verisini tutar:

- **IPM Sites** (`field.operation.pest.site`): müşteri tesisi, adres,
  kroki/kat planı görseli ve istasyon sayısı.
- **Monitoring Stations** (`field.operation.pest.station`): tuzak/istasyon
  kaydı; tip (yem, yapışkan, ışık, feromon, diğer), konum, kroki üzerindeki
  yüzde koordinatı, aktivite eşiği, hedef zararlı türleri, `IPM-` referans
  sequence'i ve QR kodu.
- **IPM Detections** (`field.operation.pest.detection`): istasyonda görülen
  zararlı kaydı; tür, tarih, adet, şiddet, fotoğraf, koordinat, servis
  (`field.operation`) bağlantısı, alınan aksiyon/öneri ve eşik aşım bayrağı.
- **Threshold Exceeded**: eşiği aşan tespitlerin yönetici listesi.
- **IPM Trend Analysis**: tespitler üzerinde list/pivot/graph ekranları
  (zararlı türü × dönem, adet toplamı).
- **IPM Trend Report (PDF)**: dönem × tür matrisi, tür dağılımı, eşik aşım
  tablosu ve özet göstergeler; site ve tür filtresiyle.

## 2. Bağımlılıklar

- `field_operation_pest` — pest servis alanları, zararlı türü kataloğu
  (`field_operation_pest_common`) ve servis menüleri.
- Python `qrcode` (PIL ile) — istasyon QR kodu üretimi; `field_operation_machine`
  ile aynı bağımlılık.

## 3. Metrik tanımları

- **Kapsam**: seçilen tarih aralığındaki `field.operation.pest.detection`
  kayıtları; isteğe bağlı site ve zararlı türü filtresi.
- **Eşik aşımı**: `count > station.activity_threshold`. Eşik 0 ise her tespit
  aşım sayılır. Bayrak stored hesaplanır; istasyon eşiği veya tespit adedi
  değiştiğinde yeniden hesaplanır.
- **Dönem**: ay (varsayılan), çeyrek veya yıl. Veri olmayan dönemler sıfır
  olarak görünür; trend çizgisi delikli olmaz.
- **Adet toplamı**: tespit satırlarındaki `count` alanının toplamı; tür
  kırılımı ve dönem toplamı bu değeri kullanır.
- **Tespit sayısı**: kayıt sayısı (`__count__`); adet toplamından farklıdır
  (bir tespit satırı birden fazla zararlı adedi taşıyabilir).
- **İstasyon sayısı**: dönemde en az bir tespiti olan farklı istasyon sayısı.

## 4. Kroki ve koordinat

Kroki `floor_plan` binary alanında `ir.attachment` olarak tutulur; istasyon
koordinatları sayfanın sol-üst köşesinden itibaren yüzde (0-100) değeridir ve
`@api.constrains` ile sınırlanır. Bu sürümde kroki görseli formda gösterilir;
istasyon işaretlerinin görsel üzerine çizilmesi sonraki iterasyonda OWL
bileşeniyle eklenecektir.

## 5. Kurulum ve test

    odoo-bin -d <db> -i field_operation_pest_ipm --stop-after-init

    odoo-bin -d <db> -u field_operation_pest_ipm --test-enable \
        --test-tags /field_operation_pest_ipm --stop-after-init

## 6. Sınırlar

- Kroki etkileşimli değildir; istasyon koordinatları kayıt altına alınır,
  görsel üzerine yerleştirme henüz yoktur.
- Eşik istasyon bazındadır; zararlı türü bazlı ayrı eşik tablosu yoktur.
- QR kodu istasyon referansını taşır (`IPM-STATION:<referans>`); mobil okutma
  akışı bu modülün kapsamında değildir.
