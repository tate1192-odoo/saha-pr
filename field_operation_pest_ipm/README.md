# Field Operation Pest IPM

> Haşere kontrol servisleri için entegre zararlı yönetimi (IPM) izleme katmanı.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.5.0`

## 1. Genel Bakış

`field_operation_pest` modülünün servis odaklı pest kayıtlarının yanında,
saha izleme verisini tutar:

- **IPM Sites** (`field.operation.pest.site`): müşteri tesisi, adres,
  kroki/kat planı görseli ve istasyon sayısı. Müşteri + tesis adı yalnız aktif
  kayıtlar arasında tekildir; arşivlenen tesisin adı yeniden kullanılabilir.
  İstasyonu veya CAPA aksiyonu olan tesis silinemez (arşivlenir); CAPA kayıtları
  denetim kanıtı olduğu için tesisle birlikte silinmez.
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
- **CAPA Actions** (`field.operation.pest.capa`): düzeltici/önleyici faaliyet
  kaydı; tesis, istasyon/tespit bağlantısı, problem, kök neden, aksiyon planı,
  sorumlu, açılış/termin/kapanış tarihleri, durum (Açık → Devam Ediyor →
  Tamamlandı → Doğrulandı / İptal) ve etkinlik doğrulaması (etkin / etkin
  değil / bekliyor, doğrulama tarihi, doğrulayan, doğrulama notu). Referans
  `CAPA-00001` olarak otomatik üretilir; termini geçmiş ve kapanmamış aksiyon
  `Gecikmiş` işaretlenir.
- **Threshold Exceeded**: eşiği aşan tespitlerin listesi.
- **IPM Trend Analysis**: tespitler üzerinde list/pivot/graph ekranları;
  pivot ve graph müşteri → lokasyon kırılımıyla, dönem sütunlarıyla çalışır.
- **IPM Trend Report (PDF)**: özet göstergeler, dönem bazlı aktivite trend
  grafiği (CSS çubuklar; eşiği aşan dönemler sarı), müşteri → lokasyon
  satırları × dönem sütunları (adet), hiyerarşik zararlı türü dağılımı, eşik
  aşım tablosu, **problem alanları** (eşiği aşan tesisler; şiddet, etkilenen
  istasyon, aşım sayısı, en kötü adet/eşik, toplam adet), **istasyon tipine
  göre yakalama analizi** (istasyon, tespit, adet, pay, istasyon başına
  ortalama) ve **CAPA tablosu + etkinlik doğrulaması** (özet satırı: açık /
  devam ediyor / tamamlandı / doğrulandı / iptal / etkin / etkin değil /
  doğrulama bekliyor / gecikmiş). CAPA tablosu en yeni 30 aksiyonu basar,
  fazlası "Showing the latest 30 of N" notuyla belirtilir; özet satırı tüm
  kapsamı sayar. Müşteri, tesis ve zararlı türü filtresiyle (A4 yatay); en
  fazla 12 dönem sütunu taşır, daha uzun aralıkta gruplamayı kaba seçin.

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
- **Aktivite trend grafiği**: dönem başına toplam zararlı adedi; çubuk
  yüksekliği en yüksek döneme oranlıdır (tepe dönem 62px), o dönemde eşiği
  aşan tespit varsa çubuk amber (`#facc15`), yoksa çay yeşilidir (`#1e5b3e`).
- **Yakalama (catch) analizi**: dönemde tespit olan istasyonların tipi (yem,
  yapışkan, ışık, feromon, diğer) bazında istasyon sayısı, tespit sayısı,
  zararlı adedi, payı ve istasyon başına ortalama adedi.
- **Problem alanları**: yalnız eşiği aşan tespiti olan tesisler; satır bazında
  en yüksek tespit şiddeti (Düşük/Orta/Yüksek), etkilenen farklı istasyon
  sayısı, aşım sayısı, en kötü `adet / eşik` ve tesisteki toplam adet. Sıralama
  şiddet → aşım sayısı → toplam adet; en fazla 10 tesis listelenir, fazlası
  notla belirtilir.
- **CAPA kapsamı**: dönemle kesişen aksiyonlar (açılış tarihi dönem sonundan
  önce/aynı ve kapanış tarihi yok ya da dönem başından sonra/aynı). Müşteri ve
  tesis filtreleri uygulanır; zararlı türü filtresi CAPA'ya uygulanmaz. Tablo en
  yeni 30 kaydı gösterir (`CAPA_REPORT_LIMIT`), özet satırı tüm kapsamı sayar;
  kırpıldığında not basılır.
- **CAPA tutarlılığı**: tamamlandı/doğrulandı durumu kapanış tarihi ister;
  açık aksiyonun kapanış tarihi olamaz; doğrulama alanları (tarih, doğrulayan,
  sonuç) birlikte doldurulur. Aksiyonlar şirket kayıt kuralına tabidir.
- **Gecikmiş aksiyon**: termin tarihi bugünden önce ve durum Açık / Devam
  Ediyor ise doğrudur (Tamamlandı, Doğrulandı, İptal kapanmış sayılır).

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
- Trend grafiği JS/canvas kullanmadan CSS çubuklarla çizilir (wkhtmltopdf
  uyumu); çizgi grafiği yoktur. Eşik aşan dönemler hem amber renkle hem `*`
  işaretiyle gösterilir (siyah-beyaz basım için).
- İstasyon kayıp/hasar durumu takibi ve yıllık derin değerlendirme tarihi alanı
  bu sürümde yoktur; CAPA kayıtları istasyon/tespit seviyesinde manuel açılır.
- Doğrulanmış (`verified`) CAPA için doğrulama tarihi, doğrulayan ve etkinlik
  sonucu zorunludur; etkinlik alanlarından biri girildiyse üçü birlikte
  doldurulmalıdır.
