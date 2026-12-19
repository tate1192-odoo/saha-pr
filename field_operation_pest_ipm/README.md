# Field Operation Pest IPM

> Haşere kontrol servisleri için entegre zararlı yönetimi (IPM) izleme katmanı.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.1.0`

## 1. Genel Bakış

`field_operation_pest` modülünün servis odaklı pest kayıtlarının yanında,
saha izleme verisini tutar:

- **IPM Sites** (`field.operation.pest.site`): müşteri tesisi, adres,
  kroki/kat planı görseli ve istasyon sayısı. Müşteri + tesis adı yalnız aktif
  kayıtlar arasında tekildir; arşivlenen tesisin adı yeniden kullanılabilir.
  İstasyonu olan tesis silinemez (arşivlenir).
- **Monitoring Stations** (`field.operation.pest.station`): tuzak/istasyon
  kaydı; tip (yem, yapışkan, ışık, feromon, diğer), konum, kroki üzerindeki
  yüzde koordinatı, aktivite eşiği, hedef zararlı türleri, tekil `IPM-`
  referansı ve QR kodu.
- **IPM Detections** (`field.operation.pest.detection`): istasyonda görülen
  zararlı kaydı; tür, tarih, adet, şiddet, fotoğraf, koordinat, pest servisi
  (`field.operation`) bağlantısı, alınan aksiyon/öneri ve eşik aşım bayrağı.
- **Zararlı türü alt kırılımı**: `field.operation.pest.type` bu modül kurulu
  iken iki seviyeli hiyerarşi taşır (`parent_id` / `child_ids`); ör. `Fare` →
  `Ev faresi`, `Lağım faresi`. Görünen ad `Fare / Lağım faresi` olur.
- **Threshold Exceeded**: eşiği aşan tespitlerin listesi.
- **IPM Trend Analysis**: tespitler üzerinde list/pivot/graph ekranları;
  pivot ve graph müşteri → lokasyon kırılımıyla, dönem sütunlarıyla çalışır.
- **IPM Trend Report (PDF)**: müşteri → lokasyon satırları × dönem sütunları
  (adet), hiyerarşik zararlı türü dağılımı, eşik aşım tablosu ve özet
  göstergeler; müşteri, tesis ve zararlı türü filtresiyle (A4 yatay). Tablo en
  fazla 12 dönem sütunu taşır; daha uzun aralıkta gruplamayı kaba seçin.

## 2. Bağımlılıklar

- `field_operation_pest` — pest servis alanları, zararlı türü kataloğu
  (`field_operation_pest_common`) ve servis menüleri. Katalog modülüne
  dokunulmaz; `parent_id` / `child_ids` bu modülde `_inherit` ile eklenir, yani
  yalnız IPM kuruluyken vardır.
- Python `qrcode` (PIL ile) — istasyon QR kodu üretimi; `field_operation_machine`
  ile aynı bağımlılık.

## 3. Metrik tanımları

- **Kapsam**: seçilen tarih aralığındaki `field.operation.pest.detection`
  kayıtları; isteğe bağlı müşteri, tesis ve zararlı türü filtresi. Üst zararlı
  türü seçilince alt türleri de kapsama girer.
- **Eşik aşımı**: tespit kaydı anındaki istasyon eşiği `activity_threshold`
  alanına kopyalanır (snapshot); `is_over_threshold = count > activity_threshold`
  stored hesaplanır. İstasyonun eşiği sonradan değişse bile eski tespitlerin
  eşiği ve aşım bayrağı değişmez; yalnız yeni tespitler yeni eşiği alır. Eşik 0
  ise her tespit aşım sayılır.
- **Dönem**: ay (varsayılan), çeyrek veya yıl. Veri olmayan dönemler sıfır
  olarak görünür; trend çizgisi delikli olmaz.
- **Adet toplamı**: tespit satırlarındaki `count` alanının toplamı; müşteri
  satırı, tür kırılımı ve dönem toplamı bu değeri kullanır.
- **Tespit sayısı**: kayıt sayısı (`__count__`); adet toplamından farklıdır
  (bir tespit satırı birden fazla zararlı adedi taşıyabilir).
- **İstasyon sayısı**: dönemde en az bir tespiti olan farklı istasyon sayısı.
- **Müşteri / lokasyon satırları**: her müşteri için toplam satırı, altında
  tesis (lokasyon) satırları; dönem sütunları adet toplamını taşır.
- **Zararlı türü dağılımı**: üst tür satırı alt türlerinin toplamı (+ üst türe
  doğrudan girilen tespitler), altında girintili alt tür satırları.
- **Eşik aşım tablosu**: en güncel 10 tespit; toplam aşım sayısı özette tam
  görünür, tablo kısaltıldığında raporda "Showing the latest 10 of N" notu
  basılır.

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
- Zararlı türü alt kırılımı iki seviyeyle sınırlıdır; `forms_pest` ve
  `field_operation_mobile_api` gibi kardeş modüller hiyerarşiyi görmez (alanlar
  yalnız IPM kuruluyken vardır).
- IPM menüleri ve ekranları `service_group_all` (Head Office) grubuna açıktır;
  saha çalışanı (`service_group_worker`) IPM modellerine ACL üzerinden erişemez.
