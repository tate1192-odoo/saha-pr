# Changelog — saha (field_operation suite)

Bu dosya repodaki modül suite'inin değişim kaydıdır. Sürüm numaraları her modülün
kendi `__manifest__.py` dosyasında tutulur; aşağıdaki tablo manifestlerden üretilir
(`python3 scripts/changelog_check.py --write`) ve CI'da aynı script'le denetlenir —
elle düzenlenmez. Yeni kayıt listeye en üstten eklenir.

Biçim: `## [modül: sürüm] — YYYY-AA-GG — commit SHA / PR no` + açıklama

## Güncel modül sürümleri

| Modül | Sürüm | Lisans | Manifest adı |
|---|---|---|---|
| `field_operation` | `19.0.2.9.4` | AGPL-3 | Field Operation |
| `field_operation_agreement` | `19.0.1.2.0` | AGPL-3 | Field Operation Agreement |
| `field_operation_api` | `19.0.3.1.1` | AGPL-3 | Field Operation API |
| `field_operation_attendance` | `19.0.1.1.0` | AGPL-3 | Field Operation Attendance Report |
| `field_operation_contract` | `19.0.1.4.0` | AGPL-3 | Field Operation Contract Management |
| `field_operation_contract_repeat` | `19.0.2.0.0` | AGPL-3 | Field Operation Contract Repeat Wizard |
| `field_operation_contractor` | `19.0.1.1.0` | AGPL-3 | Field Operation Contractor |
| `field_operation_cost` | `19.0.1.0.0` | AGPL-3 | Field Operation Cost |
| `field_operation_disinfect` | `19.0.1.3.0` | AGPL-3 | Field Operation Disinfect |
| `field_operation_disinfect_common` | `19.0.1.0.0` | AGPL-3 | Field Operation Disinfect Common |
| `field_operation_flue` | `19.0.1.0.0` | AGPL-3 | Field Operation Flue |
| `field_operation_forms` | `19.0.1.2.0` | AGPL-3 | Field Operation Forms |
| `field_operation_forms_api` | `19.0.1.3.0` | AGPL-3 | Field Operation Forms API |
| `field_operation_forms_disinfect` | `19.0.1.0.0` | AGPL-3 | Field Operation Forms Disinfect |
| `field_operation_forms_ext` | `19.0.1.1.0` | AGPL-3 | Field Operation Forms Extension |
| `field_operation_forms_grease_duct` | `19.0.1.0.0` | AGPL-3 | Field Operation Forms Grease Duct |
| `field_operation_forms_pest` | `19.0.1.0.0` | AGPL-3 | Field Operation Forms Pest |
| `field_operation_gantt` | `19.0.1.2.0` | AGPL-3 | Field Operation Gantt |
| `field_operation_geolocation` | `19.0.1.12.0` | AGPL-3 | Field Operation Geolocation |
| `field_operation_geolocation_board` | `19.0.1.7.0` | AGPL-3 | Field Operation Route Board |
| `field_operation_grease_duct` | `19.0.1.2.0` | AGPL-3 | Field Operation Grease Duct |
| `field_operation_holiday` | `19.0.1.1.0` | AGPL-3 | Field Operation Time Off |
| `field_operation_invoice` | `19.0.1.0.1` | AGPL-3 | Field Operation Invoice |
| `field_operation_machine` | `19.0.1.2.0` | AGPL-3 | Field Operation Machine |
| `field_operation_map` | `19.0.1.1.0` | AGPL-3 | Field Operation Map |
| `field_operation_mobile_demo` | `19.0.1.0.0` | AGPL-3 | Field Operation Mobile Demo |
| `field_operation_pest` | `19.0.1.3.0` | AGPL-3 | Field Operation Pest |
| `field_operation_pest_analysis` | `19.0.1.0.1` | AGPL-3 | Field Operation Pest Analysis |
| `field_operation_pest_common` | `19.0.1.0.0` | AGPL-3 | Field Operation Pest Common |
| `field_operation_pest_ipm` | `19.0.1.7.0` | AGPL-3 | Field Operation Pest IPM |
| `field_operation_repeat` | `19.0.1.1.0` | AGPL-3 | Field Operation Repeat |
| `field_operation_report` | `19.0.1.2.0` | AGPL-3 | Field Operation Report |
| `field_operation_resequence` | `19.0.1.0.0` | AGPL-3 | Field Operation Resequence |
| `field_operation_sale` | `19.0.1.0.3` | AGPL-3 | Field Operation Sale |
| `field_operation_stock` | `19.0.1.1.0` | AGPL-3 | Field Operation Stock |
| `field_operation_timesheet` | `19.0.1.0.0` | AGPL-3 | Field Operation Timesheet |
| `field_operation_whatsapp` | `19.0.1.1.0` | AGPL-3 | Field Operation WhatsApp |
| `field_operation_worker` | `19.0.1.2.0` | AGPL-3 | Field Operation Worker |

## [field_operation_flue: 19.0.1.0.0] — 2026-12-29 — #147

### Yeni modül: baca temizlik raporu (İBD-10001)

- `field.operation` üzerine baca alanları: rapor no (`FLU-<yıl>-` serisi, yalnız servis
  tipi `flue` olan operasyonlarda), yetki belge no, doğalgaz tesis no, baca tipi
  (ısıtma/pişirme) + ısıtma cihazı, kullanılan yakıt türü, baca türü, baca yapı cinsi,
  yetkili belge no / geçerlilik / iletişim, araç plaka no, yapılamayan işler, sonraki
  temizlik tarihi.
- Yeni modeller: `field.operation.flue.line` (ölçüm satırları: sistem / serbest ölçü /
  adet / not) ve `field.operation.flue.check` (formun 10 sorusu, Evet/Hayır).
- Kontrol listesi baca operasyonunda otomatik oluşturulur; tip sonradan `flue`
  yapıldığında eksik maddeler tamamlanır, mevcut cevaplar korunur.
- `field.operation.type` seçimine `flue`; "Flue" sayfası yalnız bu tipte görünür.
- QWeb PDF "Baca Temizlik Raporu": müşteri + kontak + adres, baca bilgileri, ölçüm
  tablosu, kontrol listesi (Evet/No sütunlarında X), yapılamayan işler, yetkili ve firma
  bilgileri, imzalar.
- `i18n/tr.po` + `.pot`, README, ikon; CI modül listesi ve CHANGELOG tablosu güncellendi.
- Test: 7 test (`tests/test_field_operation_flue.py`), probe DB'de yeşil.

## [field_operation: 19.0.2.9.4] — 2026-12-28 — #145

### Şube (delivery) müşteride kontak üst firmadan gelir

- **Kök neden:** 19.0.2.9.3 kuralı yalnızca kaydın kendisi ve alt ağacına bakıyordu;
  şube/delivery kaydı müşteri seçildiğinde şubenin altında kontak olmadığı için
  `contact_id` boş kalıyordu (kontaklar üst firmada; eski `address_get` yukarı
  tırmanıyor ama firmayı `is_company` diye atıyordu).
- **Düzeltme:** `_service_contact` alt ağaçta kontak bulamazsa ebeveyn zincirine
  tırmanır ve ilk kontaklı atanın kontağını döndürür. Seçici domaini yeni
  `partner_root_id` alanıyla müşterinin üst ağacını da kapsar.
- **Migration yok:** eski boş `contact_id` kayıtları bilinçli olarak boş kalır
  (geçmiş veriye dokunulmaz); gerektiğinde seçiciden seçilir.
- **Test:** `test_18_branch_customer_gets_the_head_office_contact`; `test_17`
  domain davranış testi `partner_root_id` ile güncellendi.

## [field_operation: 19.0.2.9.3] — 2026-12-28 — #144

### Müşteri firmada kontak boş kalıyor ve seçilemiyordu

- **Kök neden 1 (compute):** `_compute_service_contact` `address_get(["contact"])`
  kullanıyordu. Firmanın kendi `type` değeri `contact` olduğu için bu arama firma
  kaydının kendisini döndürüyor, kod da `is_company` diye `False` yapıyordu; firma
  müşterilerde alt kontaklara hiç inilmiyor, 10+ adres ve 2 kontağı olan müşteride
  `contact_id` boş kalıyordu.
- **Kök neden 2 (domain):** `contact_id` domaini `['|', ('parent_id', '=', partner_id),
  ('parent_id', '=', False)]` idi. Bir adresin altına bağlı (nested) kontaklar hiç
  eşleşmiyor, boş aramada ilk 8 sonucu da `parent_id = False` dalından rastgele
  firmalar dolduruyordu.
- **Düzeltme:** kontak araması `_service_contact()` helper'ına alındı: önce servis
  adresinin, sonra müşterinin `child_of` alt ağacındaki `type = contact` ve firma
  olmayan kişiler (id sırasıyla ilk); yoksa kişi müşteride kendisi, firma asla
  kontak olmaz. View domaini `[('is_company', '=', False), ('type', '=', 'contact'),
  '|', ('id', '=', partner_id), ('parent_id', 'child_of', partner_id)]` oldu:
  seçici compute'un seçebileceği kümeyi sunar (kişi müşteri kendisi dahil, teslimat
  adresleri ve alt firmalar hariç); müşteri boşken liste boş gelir.
- **Regresyon testleri:** `test_15_contact_computed_from_company_children`,
  `test_16_contact_under_delivery_address_is_found` (iki seviye alt adres),
  `test_17_contact_domain_offers_what_the_compute_picks` (domain davranış testi:
  firma, kişi müşteri, boş müşteri).

## [field_operation_api: 19.0.3.1.1] — 2026-12-25 — #142

### Mobil API CORS, idempotency ve test dayanıklılığı

- **CORS:** Tarayıcı `OPTIONS` ön kontrolleri artık tüm `/api/mobile/v1`
  uçlarında (form API'si dahil) kimlik doğrulamasından önce yanıtlanıyor;
  `Access-Control-Allow-Headers` listesine `X-Client-Request-Id` ve
  `X-Expected-Write-Date` eklendi. Origin whitelist'i değişmedi.
- **Idempotency:** Aynı `X-Client-Request-Id` için eşzamanlı tekrarlar yazmadan
  önce `INSERT ... ON CONFLICT DO NOTHING` ile atomik rezervasyon alıyor;
  bekleyen istek kazananın commit'ini (REPEATABLE READ snapshot'ını aşmak için
  gerekirse taze bağlantıdan) okuyup yazmayı tekrar çalıştırmıyor. 128
  karakterden uzun anahtarlar 400 ile reddediliyor; lookup ve
  `UNIQUE(user_id, request_key)` tutarlı.
- **Diğer:** Başarılı login aynı penceredeki hata sayacını sıfırlıyor; kapalı
  işte `INVALID_TRANSITION` çakışma kontrolünden önce dönüyor; okunamayan FCM
  service account dosyası cron'u çökertmiyor.
- **Testler:** `tests/test_job_schema.py` servis eklentileri kurulu değilse ilgili
  kontrolleri atlıyor, böylece `-i field_operation_api` tek başına kurulumda da
  testler geçiyor. CORS, idempotency ve login sayacı için yeni regression
  testleri eklendi.
- **Doküman:** README'deki eski form durum metni, kesik auth başlığı ve eksik
  `/meta/lookup` satırı düzeltildi.

## [field_operation_api: 19.0.3.1.0 · field_operation_forms_api: 19.0.1.3.0] — 2026-12-25 — #141

### Rename migration `pre_init_hook`'ları kaldırıldı

- Canlıda eski adlarla (`field_operation_mobile`, `field_operation_mobile_api`,
  `field_operation_forms_mobile`) kurulu müşteri olmadığı için iki modülün
  `hooks.py`, rename testleri, manifest `pre_init_hook` girdileri ve README'deki
  migration notları kaldırıldı.
- Kurulum artık temiz kurulum gibi: `-i field_operation_api` ve
  `-i field_operation_forms_api`.

## [field_operation_forms_api: 19.0.1.2.0] — 2026-12-25 — #140

### Modül adı `field_operation_forms_mobile` → `field_operation_forms_api`

- **Rename:** klasör + manifest `name` ("Field Operation Forms API"), sürüm
  19.0.1.2.0. `queue.py`'deki `/meta/forms-queue` modül adı sabiti, README ve CI
  `MODULES` listesi yeni ada geçti. Uçların yolu değişmedi (`/api/mobile/v1`).
- **Kurulu DB'ler:** `hooks.py` `field_operation_forms_mobile` kaydını yeni ada
  devralır (modül satırı, XMLID'ler, bağımlılık satırları); `-i
  field_operation_forms_api` yeter, yeniden kurulum yok.
- **Testler:** eski satırın taşınması ve eski satır yokken hook'un no-op kalması;
  yerel Odoo 19: 75 test, 0 hata + eski adlı DB'de `-i` ve `-u` uçtan uca
  doğrulandı.

## [field_operation_api: 19.0.3.0.0] — 2026-12-25 — #139

### Modül adı `field_operation_mobile_api` → `field_operation_api`

- **Rename:** klasör + manifest `name` ("Field Operation API"), sürüm
  19.0.3.0.0. İç referanslar, `field_operation_mobile_demo` ve
  `field_operation_forms_mobile` depends/importları, CI `MODULES` listesi ve
  README'ler yeni ada geçti. Uçların yolu değişmedi (`/api/mobile/v1`).
- **Kurulu DB'ler:** `hooks.py` iki eski adı da devralır:
  `field_operation_mobile` (saha-mobil PWA modülü bu adı kullanmaya devam eder,
  ona dokunulmaz) ve `field_operation_mobile_api`. `-i field_operation_api`
  modül satırını, XMLID'leri, bağımlılık satırlarını ve
  `cors_origins` sistem parametresini yeni ada taşır; yeniden kurulum yok.
- **Testler:** iki eski ad için taşıma, PWA dokunulmazlığı ve CORS parametresi
  testi eklendi. Yerel Odoo 19: 73 test, 0 hata + eski adlı DB'de `-i` ve
  ardından `-u field_operation_forms_mobile` uçtan uca doğrulandı.

## [field_operation_mobile_api: 19.0.2.0.0 · field_operation_forms_mobile: 19.0.1.1.0] — 2026-12-25 — #138

### Mobil API forms'tan ayrıldı: form uçları field_operation_forms_mobile'de

- **Bağımlılık:** `field_operation_mobile_api` artık `field_operation_forms`'a
  bağımlı değil (`depends: field_operation, hr`). Form modülünü istemeyen
  müşteri yalnız mobil API'yi kurar; kurulumda forms modülleri gelmez.
- **Taşınan uçlar** (`field_operation_forms_mobile`, aynı `/api/mobile/v1`
  öneki ve bearer token): `GET /jobs/<id>/forms`, `GET/POST /forms/<id>`,
  `POST /forms/<id>/signature`, `POST /forms/<id>/complete`,
  `GET /meta/forms`, `GET /meta/service-types`. Flat kuyruk (`GET /forms`,
  `GET /meta/forms-queue`) zaten bu modüldeydi.
- **Kod:** `controllers/forms.py` + form şema listeleri (`FORM_FIELDS`,
  `TYPE_FIELDS`, `TYPE_LINES`, `SIGNATURE_FIELDS`, `service_type_of`)
  `field_operation_forms_mobile/schema.py`'ye, meta uçları
  `controllers/meta.py`'ye taşındı; generic şema yardımcıları
  `field_operation_mobile_api.schema`'da kaldı. README iki modüle bölündü.
- **Testler:** form akışı + idempotency/409 testleri
  `field_operation_forms_mobile/tests/test_forms_api.py`'ye taşındı; mobile_api
  testlerinde forms referansı kalmadı. Yerel Odoo 19: 71 test, 0 hata.

## [field_operation_geolocation_board: 19.0.1.7.0] — 2026-12-21 — #137

### Aynı adresteki işler: yığın pin + popup listesi, kenar çubuğunda durak listesi

- **Harita:** aynı koordinattaki (5 ondalığa yuvarlanmış) duraklar tek pine
  toplanır; pin ilk durağın numarasını taşır, köşesindeki rozet o adresteki iş
  sayısını gösterir. Tıklayınca popup'ta her iş bir satır: numara (takım rengi),
  iş no, saat, "✓ tamamlandı · bitiş saati" ve **İşi Aç**. Tek duraklı pin
  davranışı değişmedi. Gruplama `day_board_helpers.groupStopsByCoordinate`.
- **Kenar çubuğu:** takım satırındaki liste ikonu o takımın duraklarını açar
  (numara, iş no, saat, tamamlandı); satıra tıklayınca iş formu açılır.
- **Test:** Hoot `groupStopsByCoordinate` (yığınlama, konumsuz duraklar dışarıda,
  sıra korunur).

## [field_operation_geolocation_board: 19.0.1.6.1] — 2026-12-21 — #136

### Geçmiş gün modu düzeltmesi

- Pano JS'i `include_done: false` gönderdiği için sunucunun "geçmiş gün
  otomatik kapanmışları dahil et" kararı eziliyordu; 03.12.2026'da ekranda yine
  3 takım / 3 durak görünüyordu. `load()` artık parametreyi yalnız *Kapanmışlar*
  anahtarı açıkken gönderiyor; yoksa kararı sunucu veriyor (geçmiş gün: kapanmışlar
  dahil, bugün: açık işler).

## [field_operation_geolocation: 19.0.1.12.0 · field_operation_geolocation_board: 19.0.1.6.0] — 2026-12-21 — #135

### Rota panosu: geçmiş gün kontrolü (kapanmış işlerle, GPS'siz)

- **`_day_operations_for_team(..., include_done=False)`:** geçmiş gün incelemesi
  için kapanmış (`done`) işleri de döndürür; iptal (`cancel`) hiçbir modda gün
  planına girmez. Plan sihirbazı varsayılanı değişmedi (açık işler).
- **Pano `_day_board_data(..., include_done=None)`:** `None` → geçmiş günlerde
  `True`, bugün/gelecekte `False`. Payload `include_done` alanını ve durak başına
  `done` + `end_time` (yerel bitiş saati) alanlarını taşır; takımda `done_total`.
  Controller `include_done` parametresini geçirir.
- **JS/OWL:** geçmiş günde kapanan duraklar soluk işaretçiyle çizilir, popup'ta
  "✓ tamamlandı · SS:AA" görünür; KPI'ya `tamamlandı` sayacı, takım satırına
  `done/total` rozeti eklendi. Bugün için *Kapanmışlar* anahtarı (geçmiş günde
  otomatik, anahtar gizli). Boş/renk/dark mode davranışları korunuyor.
- **i18n:** `Completed` / `done` çevirileri (pot + tr.po).
- **Testler:** geolocation `include_done` testi; panoda geçmiş gün otomatik
  kapanmışları alır, bugün ancak istenince alır (done + end_time + done_total).

## [field_operation_geolocation_board: 19.0.1.5.0] — 2026-12-21 — #134

### Rota panosu: renk paleti (neonlar çıktı, dark mode için halo)

- **Otomatik renk havuzu sadeleşti:** 11 Odoo kanban rengi + Odoo secondary
  paletinin soluk yarısı (23 renk). Neon kuyruk (`#ea00ff`, `#04ff00`, `#00d0ff`
  ...) ve neredeyse siyah tonlar (`#173e43`, `#5e0231`) havuzdan çıkarıldı;
  açıkça seçilmiş `team.color` renkleri yine dokunulmadan kullanılıyor.
- **Dark mode:** haritada çizginin altına açık renk halo eklendi (koyu takım
  rengi ters çevrilmiş tile'larda da görünür); kenar çubuğu şeritlerine ince
  kenarlık (açık temada koyu, koyu temada açık).
- **Test:** `test_the_automatic_palette_has_no_neon_and_no_near_black` (doygunluk
  ≤ 0.9, parlaklık ≥ 0.1, havuzda tekrar yok); board 26 test.

## [field_operation_geolocation: 19.0.1.11.0] — 2026-12-21 — #133

### Gün planı yalnız başlama tarihine göre

- **`_plan_day_domain` sadeleşti:** gün artık `start_date`'in günüyle sınırlı
  (`start_date >= gün`, `start_date < gün+1`). Dün başlayıp `end_date` boş kalan
  iş bugünün (ve yarının) planına taşınmıyor; `end_date` boşluğu "bitmedi" değil,
  sadece kapatılmadı demek.
- **Arama filtreleri:** `Today (running)` / `Tomorrow (running)` → `Today` /
  `Tomorrow`, aynı başlama-tarihi kuralıyla.
- **Etki:** plan sihirbazı, rota panosu ve "Takımsız işler" sayacı aynı domaini
  kullandığı için hepsi düzelir. uzman_v19'da Berat Aslan 22 Aralık'ta 5 taşınan +
  8 yeni = 13 durak gösteriyordu; artık 8 durak.
- **Test:** `test_a_job_belongs_to_the_day_it_starts` (dün başlayan, `end_date`
  boş ya da bugün kapanan işler bugünün planında yok).

## [field_operation_geolocation_board: 19.0.1.4.0] — 2026-12-21 — #132

### Rota panosu: boş takımlar gizli, göz ikonu geri bildirim veriyor, arama Türkçe

- **Boş takımlar varsayılan olarak gizli:** pano o gün işi olmayan (ve canlı konumu
  olmayan) takımları listelemiyor, seçime de katmıyor; kenar çubuğundaki *Boş
  takımlar* anahtarı hepsini geri getiriyor. `field.operation.team` payload'ına
  `has_work` alanı eklendi. Kalabalık şirket kadrosu panoyu doldurmuyor.
- **Göz ikonu:** durağı/başlangıcı olmayan (geometrisi boş) takımda tıklama artık
  sessiz kalmıyor, "Bu takımın bugün durağı ya da başlangıç noktası yok." uyarısı
  veriyor.
- **Türkçe arama:** `day_board_helpers.searchKey` ile İ/I/ı, ş, ğ, ü, ö, ç
  katlanıyor; "ilknur" yazınca "İlknur" bulunuyor. Takım sayacı filtrelenmiş
  listeyi gösteriyor.
- **Renk havuzu taşınca:** otomatik renk paleti bitince düşülen yedek renk artık
  açıkça seçilmiş bir takım rengini (`team.color`) çalamıyor; yalnız otomatik
  renkler tekrar kullanılıyor. Kalabalık veritabanlarında
  `test_auto_colours_do_not_take_an_explicit_teams_colour` kırmızıya dönüyordu.
- **Solo ve seçim tutarlılığı:** boş takımda solo/göz artık haritayı boşaltmıyor,
  seçim ve solo durumunu değiştirmeden uyarı veriyor; *Tümünü seç* yalnız görünür
  (filtrelenmiş) listeyi seçiyor; *Boş takımlar* kapatılınca gizlenen takımlar
  seçimden ve toplamlardan düşüyor, `load()` budaması `showEmpty` ile tutarlı. Takım
  formundan boş bir takım açılırsa boş takımlar kendiliğinden görünür oluyor.
- **Test:** `has_work` için model testi (board 25 test) ve
  `static/tests/day_board_helpers.test.js` (Hoot: `searchKey`, `teamHasWork`,
  `teamCanFrame`).

## [field_operation_geolocation: 19.0.1.10.0 · field_operation_geolocation_board: 19.0.1.3.0] — 2026-12-21

### Rota panosu: ortak sıra helper'ı, kamera/katman düzeltmeleri ve i18n

- **Ortak gün/sıra helper'ı:** `field.operation._day_operations_for_team(team, day)`
  eklendi. Plan sihirbazı (`field.operation.route.plan._day_operations`) ve pano
  (`field.operation.team._board_day_operations`) aynı metodu çağırıyor; eski
  geolocation sürümleri için pano fallback'i korunuyor. Panodaki ortak helper
  eşitlik testi artık skip edilmiyor.
- **Harita kamerası:** otomatik `fitAll` her statik çizimde değil, yalnız yeni gün
  verisi geldiğinde çalışıyor; göz ikonu başka bir takımda solo modu kapatıp
  seçili takıma odaklanıyor; seçim değişiklikleri kamerayı sıfırlamıyor.
- **Katman imzası:** statik katman imzası durak alanları, başlangıç noktası, renk
  ve solo stilini içeriyor; canlı katman aynı veri döndüğünde yeniden çizilmiyor
  (açık canlı popup korunuyor).
- **Renkler:** otomatik renk havuzundaki kopya `#649173` kaldırıldı; açık renk
  seçen takımların renkleri otomatik atamadan önce rezerve ediliyor.
- **Şablon/i18n/doküman:** `day_board.xml` içindeki `t-esc` kullanımları `t-out`
  yapıldı; `i18n/field_operation_geolocation_board.pot` eklendi; README ve modül
  tanıtımındaki kurulum/test sayısı bilgileri güncellendi.
- **Testler:** panoya otomatik/açık renk çakışması regresyon testi eklendi.

**Doğrulama:** temiz veritabanında `-i field_operation_geolocation_board`, ardından
`-u field_operation_geolocation,field_operation_geolocation_board --test-tags=/field_operation_geolocation_board,/field_operation_geolocation`
→ `0 failed, 0 error(s) of 89 tests`; `ruff check` ve `changelog_check.py --check` temiz.

## [field_operation_pest_ipm: 19.0.1.7.0] — 2026-12-20 — #130

### IPM Programı: muayene, tür bazlı eşik, IPM CAPA ve kapsama KPI'ları

- **İstasyon muayenesi** (`field.operation.pest.check`): sıfır aktivite dahil rutin
  kontrol kaydı; tarih, denetçi, servis, sonuç (aktivite yok/var), istasyon durumu
  (sağlam/hasarlı/kayıp/temizlik gerekli), sonraki kontrol tarihi, fotoğraf, not
  ve bağlı tespitler. Referans `CHK-` serisi.
- **Tür bazlı eşik yönetimi**: istasyon varsayılan eşik modu (sayı limiti / sıfır
  tolerans / sadece izleme) ve zararlı türü bazlı eşik satırları; tespit
  snapshot'ı önce tür satırı, sonra üst tür satırı, yoksa istasyon varsayılanı
  kullanır. İstasyon veya tür değişince snapshot yenilenir.
- **Tespit zenginleştirme**: gözlem türü (canlı/ölü zararlı, dışkı, iz, hasar,
  yem tüketimi, yuva, diğer), opsiyonel muayene bağlantısı, bağlı pest
  servisindeki biyosidal uygulama satırlarının görünürlüğü ve tespitten
  eşikliyse CAPA açma/bağlantılı CAPA'ya geçme.
- **CAPA IPM hiyerarşisi**: müdahale kategorisi (dışlama/kanıtlayıcı önlem,
  sanitasyon, depolama-habitat, mekanik, biyolojik, kimyasal, izleme/eğitim,
  diğer).
- **Rapor**: muayene kapsaması KPI tablosu (muayene sayısı, aktivite yok/var,
  pozitif muayene %, kontrol edilen/aktif istasyon ve kapsama %).
- **Güvenlik/veri**: muayene ve eşik modelleri için ACL + çok şirket kuralı;
  istasyon silme koruması muayene kayıtlarını da kapsar. README, `.pot`/`tr.po`
  ve 8 yeni test eklendi; toplam 37 IPM testi.

## [field_operation_pest_ipm: 19.0.1.6.0] — 2026-12-20 — #129

### IPM denetim izi ve veri tutarlılığı

- Tespit eşiği snapshot'ı sunucu denetimine alındı: `create`/`write` sırasında
  istemcinin gönderdiği `activity_threshold` yok sayılır, yalnız istasyonun
  güncel eşiği yazılır; istasyon değişince snapshot yenilenir.
- Denetim kaydı koruması: normal kullanıcı tespit silemez; tespiti veya CAPA
  aksiyonu olan istasyon silinemez (arşivlenir).
- Tespit–servis bağlantısı müşteri ve şirket uyumuyla doğrulanır; enlem/boylam
  aralık kontrolleri eklendi.
- CAPA kapanış kuralları sıkılaştı: iptal dahil kapanmış durumlar kapanış tarihi
  ister, açık/devam eden durumlar kapanış tarihi taşıyamaz, doğrulama kapanıştan
  önce olamaz ve tamamlanmış/doğrulanmış aksiyon kök neden ister.
- PDF raporu gerçek yazdırma kullanıcısı ve zamanını basar.

## [field_operation_mobile_api: 19.0.1.4.1] — 2026-12-19 — #127

### Eski modül adından otomatik geçiş

- `pre_init_hook` eklendi (`hooks.py`): veritabanında `field_operation_mobile`
  kaydı API modülüne aitse `ir_model_data` satırları ve
  `ir_module_module_dependency` adları `field_operation_mobile_api`'ya taşınır,
  eski `ir_module_module` satırı silinir. Cron ve kayıt kuralları çoğalmaz,
  elle temizlik gerekmez; `-i field_operation_mobile_api` (ya da bağımlı bir
  modülün `-u`'su) yeterlidir.
- Aynı addaki `/saha` PWA modülüne (saha-mobil) ait kurulumlara dokunulmaz:
  yalnız API'nin tanımladığı XML ID'ler (ör. `ir_cron_push_send`,
  `access_mobile_token_system`) işaret olarak kullanılır, bunlar yoksa hook
  hiçbir şey yapmaz.
- Modellerin teknik adları (`field.operation.mobile.*`) ve tablolar aynı
  kaldığı için tablo/kolon taşıma yoktur.
- Test: `test_mobile_module_rename.py` iki senaryoyu kapsar (API kurulumu
  devralınır / PWA kurulumu korunur).

## [field_operation_mobile_api: 19.0.1.4.0 · field_operation_forms_mobile: 19.0.1.0.0 · field_operation_mobile_demo: 19.0.1.0.0] — 2026-12-16 — #117

### Mobil modül adı çakışması çözüldü

- Token'lı JSON API modülü `field_operation_mobile` → `field_operation_mobile_api`
  olarak yeniden adlandırıldı; `field_operation_forms_mobile` ve
  `field_operation_mobile_demo` bağımlılıkları güncellendi. CORS sistem
  parametresi de `field_operation_mobile_api.cors_origins` oldu.
- Nedeni: `/saha` PWA'sı (`saha-mobil` deposu) kurulu veritabanlarında aynı
  teknik adı (`field_operation_mobile`) kullanıyordu. Artık PWA adı kendisinde
  kalıyor; bu repo adı yalnız API modülü için kullanmıyor.
- #119 iş şeması (`schema.py`, `POST /jobs/<id>`) ve #120 push bildirimleri
  (push modelleri, `/device/push` uçları, cron, testler) yeni ad altında
  taşındı; cron XML ID'si `field_operation_mobile_api.ir_cron_push_send`,
  test mock yolları ve README referansları güncellendi. Sürüm 19.0.1.4.0.
- API modülü eski adla kurulu bir veritabanı varsa merge sonrası
  `-i field_operation_mobile_api` gerekir; PWA kurulu veritabanlarında
  `field_operation_mobile` adı PWA'da kalır.

## [field_operation_mobile: 19.0.1.3.0] — 2026-12-15 — #120 (cd5cb07)

### Mobile push bildirimleri (FCM HTTP v1, FID tabanlı)

- Yeni modeller: `field.operation.push.device` (kullanıcı, platform, hedef,
  hedef tipi `fid`/`token`, `registered_at`) ve `field.operation.push.message`
  (kuyruk: `pending`/`sent`/`failed`/`skipped`, deneme sayısı, hata, `data`
  JSON). Erişim yalnız sistem yöneticisi (`ir.model.access.csv`).
- Yeni uçlar: `POST /api/mobile/v1/device/push` (hedefi kaydeder/tazeler; aynı
  hedef telefona başka personel girince satırı onun üstüne taşır) ve
  `POST /api/mobile/v1/device/push/unregister` (yalnız çağıranın hedefini
  siler).
- Gönderici `field.operation.push.fcm`: service account JWT'sini RS256 imzalar
  (`cryptography`), OAuth2 token'ını 1 saat cache'ler, `messages:send`'e FID
  için `fid`, eski istemci için `token` alanıyla yollar (`requests`). Araya
  gateway/servis girmez. Yapılandırma:
  `field_operation.push.service_account` = JSON'un kendisi ya da sunucudaki
  dosya yolu (üretimde dosya yolu; anahtar DB'ye/repoya girmez).
- Tetikler (`field.operation` inherit): işe **yeni** eklenen personel / takım
  lideri / takım şefi (atanma) ve iş `cancel` olunca işteki herkes; değişikliği
  yapan kullanıcının kendi cihazı hariç. Cihazı kayıtlı olmayan kullanıcıya
  satır üretilmez. Bildirim `{type: "job", job_id, event}` verisi taşır
  (`assigned`/`cancelled`), metinler Türkçe.
- Kuyruk: commit sonrası `ir.cron` tetiklenir (5 dk güvenlik ağı); FCM
  `UNREGISTERED`/404 derse cihaz satırı silinir; geçici hatalarda 5 denemeye
  kadar tekrar, sonra `failed`; 30 günden eski bitmiş kayıtlar günlük cron ile
  silinir.
- Testler: `tests/test_mobile_push.py` (cihaz kaydı/yenileme/taşıma/unregister,
  atama+iptal tetikleri, aktör hariç tutma, FID/token payload'ı, 404 silme,
  geçici hatada tekrar, dosya yolu yapılandırması, purge).
  Doğrulama: probe DB (`field_operation_mobile` + pest/grease_duct/machine/
  forms_pest/disinfect kurulu) `--test-tags=/field_operation_mobile` → 59 test
  geçti; canlı FCM'e karşı sahte FID ile OAuth2 token alındı ve FCM
  `UNREGISTERED` yanıtı doğru sınıflandırıldı.

## [field_operation_pest_ipm: 19.0.1.5.0] — 2026-12-19 — #128

### CAPA denetim boşlukları, grafik cap'i ve eşik snapshot düzeltmeleri

- Güvenlik: CAPA modeli için multi-company kayıt kuralı (`security.xml`);
  kural yokken tüm şirketlerin CAPA'ları okunup yazılabiliyor ve rapora
  girebiliyordu. İki şirketli `with_user` testi.
- CAPA formu: `statusbar_visible` listesine `cancelled` eklendi (core
  statusbar widget'ı listede olmayan durumu göstermiyordu).
- CAPA tutarlılığı: `done`/`verified` kapanış tarihi ister, `open` durumda
  kapanış tarihi yasak; `is_overdue` arama metodu `in`/`not in` operatörlerini
  doğru çevirir.
- Denetim izi: `CAPA.site_id` `cascade` → `restrict`; `site.unlink()` CAPA
  kaydı olan tesisi de engeller.
- Rapor: CAPA tablosu en yeni 30 kayıtla sınırlı (`CAPA_REPORT_LIMIT`), özet
  tüm kapsamı sayar, kırpma notu basılır; grafik çubuğuna `max-width: 46px`
  (tek dönemli raporda ~163 mm blok oluyordu); eşik aşan dönemler amber renge
  ek olarak `*` işaretiyle gösterilir (siyah-beyaz basım).
- Tespit: `write()` istasyon değişince `activity_threshold` snapshot'ını yeni
  istasyonun eşiğiyle yeniler; aynı istasyonun tekrar yazılması tarihsel
  snapshot'i korur.
- Doküman/testler: manifest summary, README (sürüm 19.0.1.5.0, CAPA limiti,
  tesis silme, grafik işareti), paperformat yorumu, test docstring'i; 3 yeni
  test + genişletilmiş testler (28/28). i18n pot/tr.po 207/207.

## [field_operation_pest_ipm: 19.0.1.4.0] — 2026-12-19 — #126

### BRC/IFS trend raporu: CAPA, trend grafiği, yakalama analizi, problem alanları

- Yeni model `field.operation.pest.capa` (CAPA Actions): tesis/istasyon/tespit
  bağlantısı, aksiyon tipi (düzeltici/önleyici), problem, kök neden, aksiyon
  planı, sorumlu, açılış/termin/kapanış tarihleri, durum (Açık → Devam Ediyor →
  Tamamlandı → Doğrulandı / İptal), etkinlik doğrulaması (Bekliyor / Etkin /
  Etkin Değil; doğrulama tarihi, doğrulayan, doğrulama notu). `CAPA-00001`
  otomatik referans; gecikmiş aksiyon hesabı ve arama filtresi. Kontroller:
  bağlı istasyon/tespit aynı tesiste olmalı; tarihler açılıştan önce olamaz;
  etkinlik alanları birlikte doldurulur; Doğrulandı için doğrulama zorunlu.
- CAPA menüsü (Pest IPM → CAPA Actions), list/form/search view'ları, ACL
  (user read/write/create, manager tam yetki; saha çalışanı erişemez), tesis
  formunda CAPA akıllı düğmesi ve `action_view_capas`.
- IPM Trend Raporu'na yeni bölümler: dönem bazlı aktivite trend grafiği (JS'siz
  CSS çubuklar; eşiği aşan dönemler amber), problem alanları tablosu (şiddet,
  etkilenen istasyon, aşım sayısı, en kötü adet/eşik, toplam adet; en fazla 10
  tesis), istasyon tipine göre yakalama analizi (istasyon, tespit, adet, pay,
  istasyon başına ortalama), CAPA özeti ve tablosu (etkinlik doğrulaması ve
  doğrulama notuyla). Müşteri/tesis filtreleri CAPA kapsamına uygulanır.
- i18n: pot/tr.po yeni metinlerle güncellendi (203/203); README sürüm
  19.0.1.4.0 ve metrik tanımları. Testler 25/25 (5 yeni test); 3 sayfalık
  örnek render incelendi.

## [field_operation_pest_ipm: 19.0.1.3.0] — 2026-12-19 — #125

### PDF raporu Uzman görünümü: özel header/footer, klasik tablolar

- Modülün kendi header/footer'ı (`report/pest_ipm_header_footer.xml`):
  `pest_ipm_header` (logo solda, firma adı + adres sağda, altında 2.5px çay yeşili
  çizgi) ve `pest_ipm_footer` (Tel · e-posta · web · VKN solda, `Sayfa X / Y`
  sağda); `web.external_layout` bağımlılığı kalktı, div tabanlı (tablo/çerçeve
  yok). `_prepare_html` .header/.footer bloklarını ayırıp her sayfada tekrarlar.
- Paperformat: `margin_top 17`, `margin_bottom 9`, `margin_left 10`,
  `margin_right 5`, `header_spacing 14` (header 17-14'ten aşağı büyür; içerikle
  2-3mm boşluk kalır).
- Klasik tablo başlığı: düz çay yeşili bant (`#1e5b3e`), sarı amber büyük harf yazı
  (`#facc15`), bandın altında 2px sarı çizgi; chevron/üçgen yok. Satırlar ince
  `#d5dde6` çizgiler, çift satırlar `#f5f8fa` zebra, son satır 2px yeşil kapanış;
  değerler italik, müşteri satırları kalın düz yazı.
- Başlık 20px kalın çay yeşili + 2.5px alt çizgi; meta etiketleri uppercase koyu
  yeşil (`#15402b`), değerler italik çay yeşili (`#1e5b3e`).
- Ay gruplamasında sütun başlığı yalnız ay adı (`Oca`, `Şub`, ...; yıl dönem
  aralığında yazılı); çeyrek/yıl etiketleri (`Q3 2026`) değişmedi.
- Sabit `colgroup` genişlikleri 12 dönem sütununa göre; tür dağılımı ve eşik aşımı
  blokları `page-break-inside: avoid` ile başlığından kopmadan taşınır, ana tablo
  sayfa aşabilir kalır.
- Testler: `test_12` paperformat değerleri, `test_20` ay etiketi ("Oct") ve
  header/footer ayrımı; temiz DB'de 20/20. Görünüm 9019 sunucusundan render
  edilip sayfa sayfa kontrol edildi (header/footer 1/2 ve 2/2).

## [field_operation_pest_ipm: 19.0.1.2.0] — 2026-12-19 — #124

### PDF rapor yerleşimi, dönem sınırı ve yerel formatlar

- **Kağıt formatı**: `margin_top` 15 → 45, `margin_bottom` 15 → 25
  (`header_spacing` 10 kaldı); `web.external_layout` header/footer'ı artık
  marjlara sığıyor (header 35mm, footer 25mm).
- **Sayfa kırılımı**: üç bölümdeki `page-break-inside: avoid` kaldırıldı;
  `h3` kırılma sonrası yasak, `tr` kırılmaz, `thead` her sayfada tekrar eder.
  Uzun müşteri/lokasyon tablosu artık sayfayı aşabiliyor.
- **Dönem sütunu sınırı**: 12'den fazla dönem sütunu üreten aralık wizard'da
  `ValidationError` verir; yıl/çeyrek gruplamaları etkilenmez.
- **Dile uyumlu biçimler**: dönem etiketi `format_date("MMM yyyy")`, eşik aşım
  tarihi `format_date`, pay `formatLang`, basım zamanı `format_datetime`.
- **Template**: `o = wizard` atanır; `data-oe-model`/`data-oe-id` artık wizard'ı
  taşır (`_prepare_html` `res_ids` `[wizard.id]`).
- Testler 20'ye çıktı (`test_19` dönem sınırı, `test_20` dil formatları +
  `_prepare_html` header/footer ayrımı, `test_12` paperformat marjları).

## [field_operation_pest_ipm: 19.0.1.1.0] — 2026-12-17 — #123

### IPM analizi müşteri/lokasyon bazlı; zararlı alt türleri; denetim düzeltmeleri

- **Analiz müşteri ve lokasyon bazlı**: `IPM Trend Analysis` pivot/graph satırları
  `partner_id` → `site_id`, dönem sütunu ay; PDF ana tablosu müşteri (alt toplam) →
  lokasyon satırları × dönem sütunları (adet, tespit, eşik aşımı, istasyon, toplam).
  Kağıt formatı A4 yatay. Sihirbaza `partner_ids` (Müşteriler) filtresi eklendi;
  başlıkta müşteri, tesis ve zararlı türü kapsamı görünür.
- **Zararlı türü alt kırılımı**: `field.operation.pest.type` bu modül içinde
  `_inherit` ile iki seviyeli hiyerarşi kazandı (`parent_id` / `child_ids`,
  görünen ad `Fare / Lağım faresi`, self-parent ve üçüncü seviye constraint'i).
  Paylaşımlı `field_operation_pest_common` değişmedi. Tür dağılımı tablosu üst tür
  altında toplanır (alt tür toplamı + üst türe doğrudan girilenler), alt tür
  satırları girintili; sihirbaz tür filtresi üst tür seçilince `child_of` ile alt
  türleri kapsar.
- **Eşik anlık görüntüsü**: `detection.activity_threshold` related yerine tespit
  anındaki değeri saklar; istasyon eşiği sonradan değişince eski tespitlerin eşiği
  ve `is_over_threshold` bayrağı değişmez.
- **Güvenlik**: `service_group_worker` ACL satırları kaldırıldı (menüler zaten
  `service_group_all`); saha çalışanı IPM modellerine erişemez.
- **Silme koruması**: istasyonu olan tesis silinmek istenirse `UserError` (arşivle);
  cascade silme artık kullanıcı hatasına dönüşür.
- **Tekillik**: istasyon referansı `unique(name)` (QR çakışması biter); tesis adı
  tekilliği yalnız aktif kayıtlar arasında (`UniqueIndex ... WHERE active IS TRUE`,
  eski constraint pre-migrate ile düşürülür) — arşivli ad yeniden kullanılabilir.
- **Diğer düzeltmeler**: `operation_id` için server-side pest servis constraint'i
  (+ iç liste domain'i); `detection_count` etiketi `Detection Count` (aynı etiket
  uyarısı bitti); istasyon `create` placeholder karşılaştırması yerine boş/eksik
  adda sequence; PDF'te "Group By" etiketi `_description_selection` ile çevriliyor;
  eşik aşım tablosu kısaltıldığında "Showing the latest N of M" notu; eşik aşım
  tablosuna Customer kolonu.
- **i18n**: 138/138 Türkçe çeviri, pot/po msgid kümeleri eşit, placeholder
  uyuşmazlığı 0.
- **Doğrulama**: probe DB kopyası `-u` (migration dahil) ve sıfır DB `-i` üzerinde
  `--test-enable --test-tags /field_operation_pest_ipm` → 18 test, 0 failed,
  0 error; ruff check/format temiz; XML parse 10/10; TR etiketler DB'de doğrulandı
  (`parent_id` → "Üst Tür", rapor şablonu "Müşteri / Lokasyon").

## [field_operation_pest_ipm: 19.0.1.0.0] — 2026-12-16 — #121 (71fd6d3)

### Yeni modül: IPM izleme katmanı (tesis, istasyon, tespit, eşik, trend)

- `field.operation.pest.site`: müşteri tesisi, adres, kroki/kat planı görseli,
  istasyon sayacı; müşteri + ad başına tekillik.
- `field.operation.pest.station`: `IPM-` sequence referansı, tip (yem/yapışkan/
  ışık/feromon/diğer), kroki üzerinde yüzde konum (0-100 constrain), aktivite
  eşiği, hedef zararlı türleri, `IPM-STATION:<ref>` QR kodu, tespit sayacı.
- `field.operation.pest.detection`: istasyon/site/müşteri/firma ilişkileri,
  opsiyonel `field.operation` servis bağlantısı, zararlı türü, tarih, adet (>0),
  eşik aşımı (`count > station.activity_threshold`, stored compute; eşik
  değişince güncellenir), şiddet, fotoğraf, koordinat, aksiyon/öneri.
- Menüler: IPM Sites / Monitoring Stations / IPM Detections / Threshold
  Exceeded / IPM Trend Analysis (list-pivot-graph) / IPM Trend Report.
- `field.operation.pest.ipm.wizard` + PDF: dönem × zararlı türü matrisi, tür
  dağılımı, tespit/adet/eşik aşımı/istasyon özetleri, eşik aşan son 10 tespit;
  ay/çeyrek/yıl gruplama, site ve tür filtresi, boş dönemler sıfır görünür.
- Güvenlik: worker/user/manager ACL'leri (worker tesis/istasyon salt-okunur,
  tespit yazabilir), üç modelde multi-company record rule, action `group_ids`.
- i18n: 119/119 Türkçe çeviri (`i18n/tr.po`), placeholder uyuşmazlığı yok.
- Doğrulama: uzman kopyası probe DB'de `-i`/`-u field_operation_pest_ipm
  --test-enable --test-tags /field_operation_pest_ipm` → 12 test, 0 failed,
  0 error; ruff check temiz; XML/py/manifest kontrolleri geçti; TR alan/action
  çevirileri DB'de doğrulandı.

## [field_operation_mobile: 19.0.1.2.0] — 2026-12-14 — #119 (22052ba)

### İş şeması servis modüllerine göre gelir; mobil iş kaydı yazma ucu

- `GET /api/mobile/v1/jobs/<id>` artık `service_type`, `fields`, `values` ve
  `lines` döner: şema sunucuda kurulu modüllere göre kurulur
  (`field_operation_pest` → `pest` işlerinde pest alanları + `pesticide_ids`,
  `field_operation_grease_duct` → `grease_duct` işlerinde baca alanları +
  `grease_duct_ids`, `field_operation_machine` → her işte makine alanları).
  Modül kurulu değilse alan `fields_get`te olmadığı için şemaya girmez;
  ilişki yalnızca beyaz liste + alan varlığı ile kurulur, yeni bağımlılık yok.
- Yeni `POST /api/mobile/v1/jobs/<id>`: `description`, `solution` ve kurulu
  eklentinin `readonly` olmayan alanlarını, satır bloklarını (`id` varsa
  güncelle, yoksa oluştur) kaydeder. `status`/`name`/`signed` ve temel iş
  alanları yok sayılır; durum yine `/jobs/<id>/status`. Idempotency
  (`X-Client-Request-Id`) ve 409 çakışma (`X-Expected-Write-Date`) form
  kaydetme ile aynı.
- `GET /api/mobile/v1/meta/jobs?type=<servis kodu>` o tipin alanlarını ve satır
  şemasını döner.
- Şema/beyaz liste/yardımcılar `schema.py`'ye taşındı (`meta.py` dışa aktarmaya
  devam eder, form uçları davranışı değişmedi).
- Doğrulama: `tmp_mschema` (ci_saha_full kopyası; pest, grease_duct, machine
  kurulu) `-u field_operation_mobile --test-tags=/field_operation_mobile` →
  0 failed, 0 error(s) of 40 tests.

## [field_operation_report: 19.0.1.2.0] — 2026-12-14 — #118 (4d93587)

### Rapor formu ve rapor yetkileri bakımı

- Wizard tarih varsayılanları literal string'den callable'a çevrildi (Odoo 19'da
  string literal sayılıyordu, form geçersiz tarihle açılıyordu); ters tarih
  aralığı artık `ValidationError` veriyor.
- `report_date` kaydın kendi şirketinin saat diliminde kesiliyor (önce
  `env.company`); `company_id` bağımlılığı eklendi.
- `_get_report_data` N+1 kaldırıldı: takım/tip başına `search_count` yerine
  metrik başına tek `_read_group`.
- Detay raporu `service_group_user`, takım raporu `service_group_all`
  `group_ids` kısıtı aldı; saha kullanıcısı tutarı göremeyince Print menüsü
  basımda patlamıyor.
- Veri Kalitesi domain'ine imzasız işler eklendi; TR çeviriler düzeltildi
  (POT yenilendi, tr.po 71/71 msgid).

## [field_operation_forms_mobile: 19.0.1.0.0] — 2026-12-05 — #114 (93a3877)

### Yeni modül: form-only mobil API (iş listesi olmadan kuyruk)

- `saha-forms-mobile-app` istemcisi için düz form kuyruğu ucu:
  `GET /api/mobile/v1/forms` — bearer token, form kaydı görünürlüğü aynı
  record rule ile sınırlı (`team_leader_id = ben` veya `person_ids.user_id = ben`).
- Parametreler: `status` (varsayılan `new,completed`), `q`, `limit` (varsayılan
  30, üst 100), `offset`, `mine` (varsayılan 1; ofis `mine=0` ile tam kitabı okur).
  Yanıt: `forms[]`, `total`, `counts` (durum başına), `has_more`.
- `GET /api/mobile/v1/meta/forms-queue` istemcinin sunucuda bu yeteneği
  görmesini sağlar (`app: forms`, modül sürümü, `features`).
- Form okuma/kaydetme/imza/tamamla uçları `field_operation_mobile`'da kalıyor;
  bu modül yalnızca form-only istemcinin giriş noktasını ekler (bağımlılık:
  `field_operation_mobile`, `field_operation_forms`).
- Doğrulama: `-i field_operation_forms_mobile --test-enable` ile 9 test
  (kuyruk kapsamı, durum filtresi, arama, sayfalama, `mine=0`, yetkisiz 403,
  meta sürümü).

## [field_operation_pest_analysis: 19.0.1.0.1] — 2026-12-05 — #113 (53b6b96)

### Pivot asset'i lazy bundle'a taşındı (web client beyaz sayfa düzeltmesi)

- Odoo 19'da graph/pivot view kodu `web.assets_backend_lazy` bundle'ında;
  `@web/views/pivot/*` import eden `pesticide_pivot.js` `web.assets_backend`
  içindeydi. Eager bundle'da bu modüller tanımsız kaldığı için backend asset
  yüklemesi kırılıyor ve modül kurulu her veritabanında web client boş
  (sadece üst menü) açılıyordu.
- Dosya `web.assets_backend_lazy` bundle'ına alındı; `pest_pesticide_pivot`
  artık lazy bundle içinde kayıt oluyor.
- Hata `-u field_operation_pest_analysis` sonrası tarayıcı konsolunda
  "modules ... have not been defined: @web/views/pivot/pivot_model,
  @web/views/pivot/pivot_view" olarak görünüyordu; düzeltmeden sonra kayboldu.

**Doğrulama:** test_uzman kopyasında `-u` + servis restart sonrası
`web.assets_backend_lazy.min.js` içinde `pest_pesticide_pivot` var,
`web.assets_web.min.js` içinde yok; konsolda asset hatası yok.

## [field_operation_mobile_demo: 19.0.1.0.0] — 2026-12-04 — #110 (174fe0a)

### Yeni modül: mobil uygulama için demo veri

- `post_init_hook` ile boş veritabanına demo verisi: 2 saha personeli
  (`saha@demo.local`, `saha2@demo.local`) ve 1 ofis yöneticisi
  (`ofis@demo.local`, parola `demo1234`), 6 müşteri, 2 servis tipi, 12 iş,
  12 form.

## [field_operation_pest_analysis: 19.0.1.0.0] — 2026-12-03 — 997e893

### PR review revizyonu

- Recurrence ve geçmiş sorguları `_read_group` ile toplandı; tüm operasyon
  kayıtlarını Python'a alma kaldırıldı.
- Müşterisiz servisler `without_partner` sayacı ve PDF dipnotuyla ayrıldı.
- Analiz pivot/graph'larında sentetik sample verisi kapatıldı.
- Pest türü toplamları dönem `_read_group` sonucundan türetildi.
- Boş müşteri ve örnek veri davranışı için regresyon kapsamı genişletildi.

**Doğrulama:** `pest_analysis_pr_review2`: `0 failed, 0 error(s) of 18 tests`.

## [field_operation_pest_analysis: 19.0.1.0.0] — 2026-12-03 — 08a1956

### Pest trend analizi repoya alındı

- Salt-okunur pest servis/tür pivot-graph-list analizleri, pestisit tüketimi,
  veri kalitesi ekranı ve dönemsel PDF trend raporu eklendi.
- v19'da geçersiz `id` ölçüleri built-in count ölçüsüne çevrildi; graph
  group-by context anahtarı düzeltildi.
- Kısmi tarih aralıklarında son çeyreğin düşmesi önlendi.
- Pestisit tüketimi `product_id + product_uom` bazında gruplandı; ürün/kök
  seviyesindeki karışık birimli alt toplamlar kaldırıldı.
- Analiz formu iş akışı ve smart button'ları taşımayan bağımsız read-only form
  olarak tanımlandı; list/pivot/graph/form action bağları açık hale getirildi.
- Core pivot/graph varsayılanlarını korumak için view priority ayarlandı.

**Doğrulama:** temiz `pest_analysis_pr_release` kurulumu ve güncellemesi
`0 failed, 0 error(s) of 17 tests`; HOOT `Passed 3 tests (17 assertions)`;
33 modüllük suite `0 failed, 0 error(s) of 514 tests`. Pre-commit, Ruff,
AST/XML ve JS syntax kontrolleri geçti.

## [Modül ikonları] — 2026-12-01

### Modül ikonları ayrıştırıldı ve eksikler tamamlandı

- Aynı PNG/SVG ikonunu paylaşan modüller için modüle özgü renk ve monogramlı
  ikon seti üretildi.
- `field_operation_disinfect_common`, `field_operation_pest_common`,
  `field_operation_repeat`, `field_operation_resequence` ve
  `field_operation_geolocation_board` için eksik ikonlar eklendi.
- `field_operation_cost`, `field_operation_forms_grease_duct`,
  `field_operation_grease_duct`, `field_operation_holiday`,
  `field_operation_report`, `field_operation_stock` ve `field_operation_timesheet`
  için eksik SVG ikonları tamamlandı.
- `field_operation`, `field_operation_gantt` ve `field_operation_whatsapp`
  ikonlarına dokunulmadı.

## [field_operation_forms_pest: 19.0.1.0.0] — 2026-12-01

### Pest forms modülü kendi başına çalışacak şekilde sadeleştirildi

- `hooks.py`, manifest hook tanımı ve `__init__.py` hook import'u kaldırıldı.
- Modül artık `field_operation_pest` modülünden XMLID veya veri taşımıyor.
- Modül yapısı Odoo standardına çekildi: `forms_security/` → `security/`,
  model dosyası `field_operation_forms_pest.py` olarak yeniden adlandırıldı.
- `forms_all` için satır kuralı eklendi; `forms_user` yalnız `new` / `completed`
  formların satırlarını görebilip yazabiliyor.
- `forms_user` için zararlı türü kataloğu ACL'i salt-okunur yapıldı; yazma
  yetkisi `forms_manager` ile sınırlandı.
- Satır `status`, `start_date`, `end_date` alanları forma related/store yapıldı;
  satır referansı kopyalamada yeniden üretiliyor (`copy=False`).
- Teslimat aksiyonu yalnız pest formlarında ve iptal olmayan kayıtlarda çalışıyor.
- Stok bağlantı alanlarının etiketi `Field Operation Form` olarak düzeltildi.

**Doğrulama:** temiz kurulum ve `19.0.1.5.0` kurulu veritabanından
`19.0.1.0.0` güncellemesi; her ikisinde de `0 failed, 0 error(s) of 8 tests`.
Güvenlik probu: `forms_all` tüm satırları gördü; `forms_user` `done` formun
satırını okuyamadı/yazamadı, zararlı türü kataloğunu yazamadı ve pest olmayan
formda teslimat başlatamadı.

## [field_operation_forms_disinfect: 19.0.1.0.0] — 2026-12-01

### Dezenfeksiyon forms modülü kendi başına çalışacak şekilde sadeleştirildi

- `hooks.py`, manifest hook tanımları ve `__init__.py` hook import'ları kaldırıldı.
- Modül artık `field_operation_disinfect` modülünden XMLID veya veri taşımıyor.
- Kendi modeli, form görünümü, security kayıtları, sequence'i, PDF'i ve e-posta
  şablonuyla bağımsız kuruluyor; ilerideki yükseltmeler yalnız kendi migration
  klasöründe yönetilecek.
- `field_operation_disinfect_common` ve `field_operation_forms` bağımlılıkları
  korundu.
- Satır record rule'larına `forms_all` için tüm veri kuralı eklendi; `forms_user`
  yalnız `new` / `completed` formların satırlarını görebilip yazabilir.
- `forms_user` için ürün kataloğu ACL'i salt-okunur yapıldı; yazma yetkisi
  `forms_manager` ile sınırlandı.
- Modül yapısı Odoo standardına çekildi: `forms_security/` → `security/`,
  `data_forms/` → `data/`, `pdf/` ve kök `ph_cl_report.xml` → `report/`.
- E-posta gövdesi dezenfeksiyon formuna uygun hâle getirildi; e-posta aksiyonu
  yalnız dezenfeksiyon formlarında ve iptal olmayan kayıtlarda çalışıyor.
- PDF tarih formatı `dd/MM/yyyy HH:mm` yapıldı. Rapor Print menüsünden
  kaldırıldı; yalnız dezenfeksiyon formundaki **Print** butonundan açılıyor.
- Satır `status`, `start_date` ve `end_date` alanları forma related/store yapıldı;
  satır referansı kopyalamada yeniden üretiliyor (`copy=False`).

**Doğrulama:** temiz kurulum ve `19.0.1.5.0` kurulu veritabanından
`19.0.1.0.0` güncellemesi; her ikisinde de `0 failed, 0 error(s) of 7 tests`.
Güvenlik probu: `forms_all` tüm satırları gördü; `forms_user` `done` formun
satırını okuyamadı/yazamadı ve ürün kataloğunu yazamadı. Rapor/e-posta probu:
15:30 doğru basıldı, rapor Print menüsüne bağlı değil, e-posta gövdesi
dezenfeksiyon metnini taşıyor.

## [field_operation_forms_pest: 19.0.1.5.0 · field_operation_forms_disinfect: 19.0.1.5.0] — 2026-12-01

### Legacy veri geçişi genel forms modüllerinden çıkarıldı

- `field_operation_forms_pest` ve `field_operation_forms_disinfect` artık kurulum
  sırasında müşteri veritabanındaki eski `field_operation_pesticide` veya
  `field_operation_disinfect` tablolarını otomatik kopyalamıyor.
- Eski satırların yeni form modellerine aktarılması, snapshot alma ve sayaç/tarih
  doğrulaması müşteriye özel migration paketinin sorumluluğunda kalıyor.
- Pest köprüsünün `pre_init_hook` yanlışlıkla taşıdığı
  `field_field_operation_pesticide__forms_id` XMLID'si `MOVED_XMLIDS` listesinden
  çıkarıldı; böylece kurulum eski kolonun sahipliğini ele almıyor.
- Dezenfeksiyon modülünün `post_init_hook` yalnızca Türkçe alan etiketini
  koruyor; veri kopyalama yapmıyor.
- Mevcut `19.0.1.3.0` migration script'leri ve `migration_utils.py` dosyaları
  kaldırıldı; legacy aktarım artık bu iki modülün kurulum/yükseltme akışında yok.

**Doğrulama:** temiz Odoo 19 veritabanında iki modül birlikte kuruldu:
`0 failed, 0 error(s) of 15 tests`. `19.0.1.4.0` kurulu veritabanından
`19.0.1.5.0` yükseltmesi de aynı sonucu verdi.

## [field_operation_resequence: 19.0.1.0.0] — 2026-11-28

### Field operation numaralarını sıkılaştıran Head Office sihirbazı

- **Yeni modül `field_operation_resequence`:** aktif ve arşiv tüm
  `field.operation` kayıtlarını `create_date asc, id asc` sırasıyla `1..N`
  yeniden numaralar; seri sayacını `N + 1`'e çeker. `prefix`/`suffix`/`padding`
  mevcut seriden korunur, biçim view'a gömülmez.
- Sihirbaz `field_operation.service_group_all` (Head Office) ile sınırlı;
  `service_group_manager` bu grubu miras alır, normal ofis kullanıcısı
  `AccessError` alır.
- Kullanıcının erişemediği şirkette iş kaydı varsa veya bir record rule kaydı
  gizliyorsa işlem reddedilir; seri `aktif + global + tarih aralıksız +
  number_increment = 1` değilse de reddedilir.
- Seri kaydı ve iş kayıtları kilitlenir; eşzamanlı kayıt oluşumu ya da seri
  numarası tüketimi tespit edilirse işlem geri alınır ve tekrar denenmesi
  istenir.
- Kırıcı davranış: eski referanslar basılı belge, e-posta ve dış sistemlerde
  metin olarak kalır. Sihirbaz elle çalıştırılmadan hiçbir kayıt değişmez;
  modül `auto_install: False` olduğu için mevcut veritabanlarına `-u`
  güncellemesiyle kurulmaz, kurulum bilinçli bir adımdır.
- 7 yeni regresyon testi eklendi.

**Doğrulama:** temiz Odoo 19 veritabanında
`-i field_operation_resequence --test-tags=field_operation_resequence`
→ `0 failed, 0 error(s) of 7 tests`. Davranış probu: 3 kayıt (biri arşivli)
→ `FO/00001..FO/00003`, PostgreSQL serisi `(50, false)` → `(4, false)`,
sonrasında yaratılan iş `FO/00004` aldı.

## [field_operation_geolocation: 19.0.1.9.0 · field_operation_geolocation_board: 19.0.1.2.0] — 2026-11-26

### GPS takibi tamamen manuel hâle getirildi

- Backend açılışında otomatik GPS başlatması kaldırıldı; konum izni yalnızca
  kullanıcı **Start GPS** ile takibi başlattığında istenir.
- `gps_tracking_active` sunucu durumu eklendi. `/field_team/stop_gps` güncel
  koordinatları temizler ve ofis paylaşımını kapatır.
- Sekme arkaplana geçince veya oturum kapanınca takip durur; periyodik ping'ler
  kullanıcının iş durumunu artık `working` olarak ezmez.
- Güncel GPS alanları ofis/Route gruplarına kısıtlandı; pano yalnızca aktif ve
  taze konumu gösterir ve takım için **GPS açık / GPS kapalı** bilgisi verir.
- 6 yeni regresyon testi eklendi.

**Doğrulama:** temiz Odoo 19 veritabanında
`-i field_operation_geolocation_board --test-tags /field_operation_geolocation,/field_operation_geolocation_board`
→ `0 failed, 0 error(s) of 88 tests`.

## [field_operation_cost: 19.0.1.0.0 · field_operation_timesheet: 19.0.1.0.0] — 2026-11-26

### Maliyet ve personel zamanı katmanı repoya alındı

- **Yeni modül `field_operation_cost`:** servis başına maliyet satırları
  (`field.operation.cost.line`), işçilik/malzeme/taşeron/araç otomatik satırları,
  tip bazlı toplamlar, ciro-kâr-marj alanları ve maliyet analizi pivot/graph
  görünümleri. `hr_hourly_cost` bağımlılığı, stok/makine/sözleşme katmanları
  opsiyonel (alan varlığına göre okunur).
- **Yeni modül `field_operation_timesheet`:** personel bazlı zaman satırları
  (`field.operation.time.line`), planlamadan öneri, ofis onayı ve onaylı satırın
  kilitlenmesi, draft/onaylı/beklenen saat toplamları, `hr_attendance` varsa
  "Time vs Attendance" karşılaştırma sihirbazı (yoksa açık hata verir).
- **Maliyet yenilemesi `sudo()` ile okur:** işi kapatan saha personelinin para
  alanlarını görme yetkisi yok; yenileme satırları göremediği için eskisini
  silemiyor, ikinci takım ekliyordu (düzeltme: `_refresh_auto_cost_lines`).
  Aynı sebeple, kapatma anında alan okuması `AccessError` atıyor ve saha
  personelinin **işi kapatmasını tamamen engelliyordu**.
- **Refresh Costs artık `service_group_all` istiyor:** eylem ofis grubuna
  açıktı ama yenilediği satırlar yalnız merkez ofise açık olduğundan ofis
  kullanıcısı butonu çalıştırdığında `AccessError` alıyordu.
- **Stored compute'lar korumalı alanları `sudo()` ile okur:** ciro/kâr/marj
  hesabı `service_price` (ofis grubu) ve maliyet satırlarını (merkez ofis)
  doğrudan okuduğu için personel tetiklediğinde patlayabiliyordu.
- **Zaman önerisi gün bazında tekilleştirir:** eskiden yalnız personele göre
  bakıyordu, aynı ekip için başka güne yapılan öneri hiç satır üretmiyordu.
- **Puantaj karşılaştırması ofise kapatıldı:** sihirbazın ACL'si
  `base.group_user`'dı ve `action_compute` grup doğrulamıyordu; saha personeli
  RPC ile tüm personelin saatlerini okuyabiliyordu.
- **Ofis kayıt kuralı çekirdekle hizalandı:** zaman satırı kuralına
  `operation_id.user_id = False` kolu eklendi (çekirdek ofis kuralının sahipsiz
  kayıt davranışı) ve ofis kontrolü `_check_office_group` gibi `AccessError`
  fırlatıyor.
- **Doküman ve çeviri:** iki modül için `README.md`, `i18n/*.pot` + `tr.po`
  (115 terim), `static/description/icon.png`, kök README modül tablosu satırları
  ve 21 regresyon testi.

**Doğrulama:** `-i field_operation_cost,field_operation_timesheet,hr_attendance`
ile temiz veritabanına kurulum, ardından `-u aynı modüller
--test-tags=/field_operation_cost,/field_operation_timesheet` →
`0 failed, 0 error(s) of 21 tests` (9 maliyet + 12 zaman satırı). Negatif
kontrol: üç düzeltme geri alınıp aynı paket çalıştırıldığında yalnız
`test_05_worker_close_rebuilds_instead_of_doubling`,
`test_03_proposal_for_another_day_adds_that_day` ve
`test_12_field_worker_cannot_run_the_reconciliation` kırmızı, kalan 18 test
yeşil. `tr.po` `i18n import -l tr_TR -w` ile yüklendi; `total_cost` →
"Toplam Maliyet", `time_approved` → "Onaylı Saat", servis formunun Costs/Zaman
Takibi sekmeleri Türkçe okundu.

## [field_operation_forms_pest: 19.0.1.4.0 · field_operation_forms_disinfect: 19.0.1.4.0] — 2026-11-24

### Pest ve disinfect forms modülleri operation modüllerinden ayrıldı

- **Yeni common modüller:** `field_operation_pest_common` ve
  `field_operation_disinfect_common`; paylaşılan kataloglar, servis tipleri ve
  ürün/şirket metadata'sı bu modüllere taşındı.
- **Bağımlılıklar:** forms modüllerinin `field_operation_pest` ve
  `field_operation_disinfect` bağımlılıkları kaldırıldı; `auto_install=False`
  yapıldı. Operation ve forms akışları ayrı veya birlikte kurulabiliyor.
- **Veri sahipliği:** common `pre_init_hook` mevcut katalog, view, ACL, selection,
  UoM ve metadata XMLID'lerini yeni sahibine aktarıyor; kayıt ID'leri ve form
  ilişkileri korunuyor.
- **Güvenlik:** form satırı ACL/rule'ları `field.operation.forms.pest` ve
  `field.operation.forms.disinfect` modellerinde; atama ve multi-company
  kuralları korunuyor.
- **Rapor:** forms dezenfeksiyon PDF'i artık PH/CL değerlerini de basıyor.
- **Uzman doğrulaması:** staging kopyasında operation modülleri kaldırıldıktan
  sonra 8.463 pest ve 1.401 disinfect form satırı, 7 zararlı türü, 11
  dezenfeksiyon ürünü ve 709 form/zararlı türü ilişkisi korundu.

## [field_operation_disinfect: 19.0.1.3.0 · field_operation_disinfect_common: 19.0.1.0.0] — 2026-11-24 — bfd6448

### Dezenfeksiyon kataloğu ortak modüle taşındı

- Dezenfeksiyon ürün/şirket metadata'sı ve servis tipi değeri yeni
  `field_operation_disinfect_common` modülüne taşındı; `field_operation_disinfect`
  operation tarafındaki köprüyü tutuyor. Eski kayıtlar
  `migrations/19.0.1.0.0/pre-migrate.py` ve hook ile taşınıyor.

## [field_operation_pest: 19.0.1.3.0 · field_operation_pest_common: 19.0.1.0.0] — 2026-11-24 — 8f973ed

### Pest kataloğu ortak modüle taşındı

- Zararlı türü, servis tipi değeri ve ürün/şirket metadata'sı yeni
  `field_operation_pest_common` modülüne taşındı; `field_operation_pest`
  operation tarafındaki köprüyü tutuyor. Eski kayıtlar
  `migrations/19.0.1.0.0/pre-migrate.py` ve hook ile taşınıyor.

## [field_operation_disinfect: 19.0.1.2.1 · field_operation_pest: 19.0.1.2.1] — 2026-11-22

### Legacy satır durumu korunuyor

- Base migration, satırın mevcut `status` değerini `COALESCE(line.status,
  operation.status)` ile koruyor. Eskiden `status` doğrudan operation'dan
  kopyalanıyordu; form kökenli satırların `completed` / `done` dağılımı
  kayboluyordu.
- `status` alanı boş olan eski satırlarda operation durumu kullanılmaya devam
  ediyor.

## [field_operation_forms_pest: 19.0.1.3.0] — 2026-11-21

### Pest form satırları bağımsız modele taşındı

- **Yeni model:** `field.operation.forms.pest` (`forms_id`) — form satırları
  artık `field.operation.pesticide` ile aynı tabloyu paylaşmıyor.
- **Operation bağı kaldırıldı:** form akışı `operation_id` oluşturmuyor;
  `_ensure_pest_operation()` ve form→operation bağlama kodu kaldırıldı.
- **Satır referansı:** `field.forms.pest` sequence'i (`BIO-F-` + 5 hane).
- **Biyosidal başlıklar ve `pest_type_ids`:** form üzerinde bağımsız alanlar
  olarak saklanıyor.
- **Stok:** `action_transfer` yeni satır modelini kullanıyor; picking
  `field_operation_form_id` ile forma bağlı kalıyor.
- **Alanlar ve tarihler:** `customer_id`, `company_id`, `user_id`, `subject`,
  `status`, `start_date`, `end_date` satırda taşınır; `create_uid`,
  `create_date`, `write_uid`, `write_date` kaynak satırdan korunur.
- **Veri geçişi:** `post_init_hook` (ilk kurulum) ve
  `migrations/19.0.1.3.0/post-migrate.py` (yükseltme) eski `forms_id` dolu
  satırları yeni modele kopyalar, başlıkları/pest türlerini operation'dan forma
  taşır, stok alanlarını picking üzerinden geri kurar.
- **Test:** temiz kurulum ve 19.0.1.2.0 üzerinden yükseltme; satır, teslimat,
  görünüm kapıları, cascade silme.

## [field_operation_forms_disinfect: 19.0.1.3.0] — 2026-11-21

### Form satırları bağımsız modele taşındı

- **Yeni model:** `field.operation.forms.disinfect` (`forms_id`) — form
  satırları artık `field.operation.disinfect` ile aynı tabloyu paylaşmıyor.
- **Operation bağı kaldırıldı:** form akışı `operation_id` oluşturmuyor;
  `_ensure_disinfect_operation()` ve form→operation bağlama kodu kaldırıldı.
- **PH/CL:** `before_ph`, `after_ph`, `before_cl`, `after_cl` form üzerinde
  normal alan olarak saklanıyor.
- **Satır referansı:** yeni modelde `name` alanı ve `field.forms.disinfect`
  sequence'i (`DIS-F-` + 5 hane) var; form satırları kendi numarasını alıyor.
- **Alanlar ve tarihler:** `customer_id`, `company_id`, `user_id`, `subject`,
  `status`, `start_date`, `end_date` satırda taşınır; `create_uid`,
  `create_date`, `write_uid`, `write_date` kaynak satırdan korunur.
- **Güvenlik:** ACL ve record rule'lar yeni modele taşındı; form ataması
  (`forms_id.team_leader_id` / `forms_id.person_ids.user_id`) ve şirket
  izolasyonu korunuyor.
- **Veri geçişi:** `migrations/19.0.1.3.0/post-migrate.py` eski `forms_id`
  dolu satırları yeni modele kopyalar, operasyon PH/CL değerlerini forma taşır.
- **Test:** form satırı, PH/CL, record rule, e-posta ve cascade silme; temiz
  kurulum ve 19.0.1.2.0 üzerinden yükseltme doğrulandı.

## [field_operation_grease_duct: 19.0.1.2.0] — 2026-11-21

### Satır modeli adı sadeleştirildi

- **Model:** `field.operation.grease.duct.line` → `field.operation.grease.duct`.
- **Veri geçişi:** `migrations/19.0.1.2.0/pre-migrate.py` eski tabloyu yeni adına
  taşır; `ir.model` ve `model_field_operation_grease_duct` XML ID'si de güncellenir.
  Mevcut ölçüm satırları, ACL'ler ve kayıt kuralları korunur.
- **Referanslar:** `grease_duct_ids`, security kuralları, i18n, testler ve README
  yeni model adını kullanır.
- **Test:** Temiz kurulum ve 19.0.1.1.0 üzerinden yükseltme; `0 failed, 0 error(s)
  of 7 tests`. Yükseltmede eski satır (`length=3.5`) korunmuştur.

## [field_operation_forms_grease_duct: 19.0.1.0.0] — 2026-11-21

### Forms köprüsü eklendi

- **Yeni modül:** `field_operation_forms_grease_duct` — servis formu kullanan müşteriler için
  yağlı kanal sekmesi, ölçüm satırları, erişim alanları ve form üzerinden basılan sertifika.
  `field_operation_grease_duct` gerektirmez; yalnız `field_operation_forms` üzerine kurulur,
  operasyon tarafı kurulu değilken de çalışır.
- **Kendi satır modeli:** `field.operation.forms.grease.duct` (`forms_id`), form tarafındaki
  ölçümleri operasyon tarafındaki `field.operation.grease.duct` kayıtlarından ayrı tutar.
- **Ayrı numara serisi:** `ir.sequence` kodu `field.forms.grease`, prefix `GRD-F-<yıl>-`, 4 hane.
  Operasyon sertifikaları `field.grease` / `GRD-` serisini kullanmaya devam eder; iki seri
  birbirinin numarasını tüketmez.
- **Tip seçimi:** `field.operation.type` seçimine `grease_duct` değerini bu modül de ekler, çünkü
  operasyon modülü kurulu olmayabilir. İki modül birlikte kurulduğunda değer tek satır olarak
  kaydedilir (`ir_model_fields_selection`), çift seçenek görünmez.
- **Test:** `field_operation_forms_grease_duct` 7 test. Yalnız köprü kurulumunda `0 failed,
  0 error(s) of 7 tests`; operasyon modülüyle birlikte `0 failed, 0 error(s) of 14 tests`.

## [field_operation_grease_duct: 19.0.1.1.0] — 2026-11-21

### Yağlı kanal operation merkezli hale getirildi

- **Bağımlılık yönü düzeltildi:** `field_operation_grease_duct` artık yalnızca
  `field_operation`'a bağlı. Satır modeli `forms_id` yerine `operation_id`
  taşıyor; `grease_duct_ids`, `grease_duct_no`, erişim alanları ve sonraki
  temizlik tarihi `field.operation` üzerinde. Satıra `company_id` (related,
  store) eklendi; şirket kuralı artık `forms_id.company_id` yerine bu alanı
  okuyor.
- **Sertifika:** rapor `field.operation` üzerinden basılıyor, üst bilgi standart
  `web.external_layout` şablonundan geliyor; `field_operation_forms.external_forms`
  bağımlılığı kalktı. Müşteri ve imza alanları `partner_id`, `form_signature`,
  `signed_by` olarak eşlendi, `t-lang` müşteri dilini izliyor.
- **Yetkiler:** satır ACL'leri ve kayıt kuralı `field_operation.service_group_worker`
  (okuma/yazma/oluşturma, silme yok), `service_group_user` (tam veri kuralı ile)
  ve `service_group_manager` gruplarına taşındı.
- **Forms köprüsü:** Servis formu kullanan müşteriler için opsiyonel
  `field_operation_forms_grease_duct` modülü ayrı PR'da geliyor; bu modül onu
  gerektirmiyor.
- **Veri geçişi:** Bu sürümden önceki kurulumu olan veritabanı yok (bu host'taki
  on beş veritabanının hiçbirinde `field_operation_grease_duct` kurulu değil), bu
  yüzden migration eklenmedi. Eski bir kurulumdan `-u` çalıştırılırsa form
  tarafındaki ölçüm satırları ve `grease_*` kolonları düşer: ölçümde 3 satır
  operation'sız kaldı ve formun sertifika numarası kolonu silindi.
- **Test:** `field_operation_grease_duct` 7 test; `-i` + `-u --test-tags`
  çalıştırmasında `0 failed, 0 error(s) of 7 tests`, `latest_version`
  `19.0.1.1.0`.

## [field_operation_disinfect: 19.0.1.2.0] — 2026-11-20

### Dezenfeksiyon operation merkezli hale getirildi

- **Bağımlılık yönü düzeltildi:** `field_operation_disinfect` artık yalnızca
  `field_operation`'a bağlı. Satır modeli `forms_id` yerine `operation_id` taşıyor;
  PH/CL alanları ve `disinfect_ids` `field.operation` üzerinde.
- **Forms köprüsü:** Yeni `field_operation_forms_disinfect` modülü forms kullanan
  müşteriler için sekme, imzalı form PDF'i, e-posta şablonu ve forms ACL/record
  rule'larını geri getiriyor. `forms_id` köprüde `_inherit` ile ekleniyor; mevcut
  kolon ve veri korunuyor.
- **Operation PDF'i:** Standart `field_operation` servis raporu, mevcut
  `o.tag_ids` bloğundan sonra inherit edilir; forms'suz müşteri dezenfeksiyon
  satırlarını ve PH/CL değerlerini aynı imzalı operation PDF'inde görüyor.
  `field_operation` çekirdeğine dokunulmadı.
- **Veri geçişi:** Uzman kopyasında 1.424 satırın 1.401'i `forms_id.operation_id`
  üzerinden operation'a bağlandı; form PH/CL değerleri operation'a kopyalandı.
  23 forms'suz eski satır operation'sız (UI'da görünmez) kaldı. Eski forms
  view/report/e-posta XMLID'leri köprüye taşındı; kopya kayıt oluşmadı.
- **Test:** `field_operation_disinfect` 4 test, `field_operation_forms_disinfect`
  7 test; ayrıca forms'suz temiz DB ve forms'lu temiz DB kurulumları doğrulandı.

## [field_operation_pest: 19.0.1.2.0] — 2026-11-20

### Pest kontrol operation merkezli hale getirildi

- **Bağımlılık yönü düzeltildi:** `field_operation_pest` artık yalnızca
  `field_operation` + `product`'a bağlı. Pestisit satırı `forms_id` yerine
  `operation_id` taşıyor; biyosidal başlıklar ve `pesticide_ids`
  `field.operation` üzerinde. Stok bağımlılığı core'dan çıktı.
- **Forms köprüsü:** Yeni `field_operation_forms_pest` modülü forms kullanan
  müşteriler için pest sekmesini, biyosidal başlıkları, zararlı türü seçimini,
  stok teslimat akışını (`action_transfer`, picking smart button) ve forms
  ACL/record rule'larını geri getiriyor. `forms_id` köprüde `_inherit` ile
  ekleniyor; mevcut kolon ve veri korunuyor. `stock.move`/`stock.picking`
  üzerindeki `field_operation_form_id` alanları da köprüye taşındı.
- **Operation PDF'i:** `field_operation` servis raporu, mevcut `o.tag_ids`
  bloğundan sonra inherit edilir; pest başlıkları, zararlı türleri ve pestisit
  satırları operation PDF'ine basılır. `field_operation` çekirdeğine
  dokunulmadı.
- **Veri geçişi:** Uzman kopyasında 8.516 satırın 8.463'ü `forms_id.operation_id`
  üzerinden operation'a bağlandı; 11 operation'sız form için operation
  oluşturuldu. 53 forms'suz eski satır operation'sız (UI'da görünmez) kaldı.
  Form biyosidal başlıkları ve 703 zararlı türü bağlantısı operation'a
  kopyalandı.
- **Görünüm temizliği:** `migrations/19.0.1.2.0/pre-migrate.py`, ters bağımlı
  `uzman_field_operation_forms` forms view'ını reload etmeden önce eski pest
  inherited view'larını siliyor; köprü aynı XMLID'lerle yeniden oluşturuyor.
- **Test:** `field_operation_pest` 4 test, `field_operation_forms_pest` 10 test;
  forms'suz ve forms'lu temiz DB kurulumları doğrulandı.

## [field_operation_contract: 19.0.1.4.0] — 2026-11-19

### Canlı veri etkileri kapatıldı (issue #54, uzman yedeğiyle ölçüldü)

- **Onaylı kaynak sipariş görünür (madde 1):** `generated_sale_ids` ve
  `action_view_sales` domaini artık yalnızca **açık** kaynak teklifi gizler
  (`order_types='contract'` ve `state in (draft, sent, cancel)`); onaylanmış teklif
  (`state='sale'`) butonda ve portalda görünür. Uzman kitabında 64 siparişin 56'sı
  onaylı, 8'i dönüştürülmüş — görünür sipariş 549 → 605. Tek domain sabiti
  (`CONTRACT_SALES_DOMAIN`) hem alan hem aksiyon hem portal için kullanılır.
- **Plan tarihleri düzenlenebilir (madde 2):** header modda `recurring_next_date` ve
  `last_date_processed` artık `readonly="line_recurrence"` (önceden `readonly="1"`);
  satır modunda salt okunur kalır. View arch'ı üzerinden test edilir.
- **Takvim kayması (madde 3):** `last_date_processed` servis tarihi tutuyorsa
  (`next = last + 1 gün` değilse) dönem yanlış yerden hesaplanıp servis günü kayıyordu
  (FOC/00005: 7 → 8). Yeni `_normalize_recurring_anchor()` çifti hizalar:
  `last = next - 1 gün`, `recurring_next_date` **değişmez**. `19.0.1.4.0`
  post-migration'ı bunu mevcut kayıtlara uygular: uzman kopyasında 11 header + 34 aktif satır
  taşındı; `remaining_count=0` olan 31 satıra dokunulmadı. Header ve satır
  `recurring_next_date` fingerprint'leri birebir aynı kaldı (plan korundu),
  dolu `(last,next)` çiftlerindeki 2 tutarsızlık giderildi.
- **Normalizasyon kapsamı:** çapa hizalaması yalnız `beginning` üretim tipinde ve
  `monthlylastday` dışındaki kurallarda uygulanır. `end` tipinde çift `next = last + 1`
  olmadığı için `last = next - 1` planı bir dönem ileri taşıyordu (ölçüm: `2026-05-01 →
  2026-06-01`); `monthlylastday`'de dönem penceresi ay sonuna kayıp mevcut
  `contract_period_start` ile eşleşmiyordu. İkisi de hizalanmaz, iki regresyon testi eklendi.
- **Yakalama politikası yazıldı (madde 4):** çalıştırma başına sözleşme başına **tek
  dönem**; kaçırılan dönem sayısı kadar çalıştırma gerekir, üretim `generation_lead_days`
  kadar önce başlar, ayrı üst sınır yok (doğal sınır çalıştırma başına bir dönem). İlk
  canlı çalıştırma planı README §5.6'da.

**Doğrulama:** temiz DB'de `-i field_operation_contract` + `-u … --test-tags=/field_operation_contract`
→ `0 failed, 0 error(s) of 89 tests` (7 yeni test: görünürlük 2, view arch 1, anchor 4).
Uzman yedeğinden alınan geçici kopyada müşteri modülleri yüklüyken upgrade rc=0, 0 ERROR;
migration `11 header + 34 aktif satır`, header/satır `next` ve tüketilmiş satır fingerprint'leri
aynı. Dry-run 10 SO + 18 operasyon (393.700 TL), gerçek tek çalıştırma da aynı 10 + 18 kaydı
üretti (SO 613 → 623, operasyon 576 → 594), hata yok. FOC/00005 planı `2026-05-07` ile 7.
günü korudu. Yeni tüketilmiş-satır guard'ı kaldırılınca hedef test kırmızı (negatif kontrol).
Kaynak `t_uzman50` üzerinde yazma/üretim yapılmadı.

## [field_operation_repeat: 19.0.1.1.0] — 2026-11-19

### Seri kaydırma `field_operation_repeat`'ten çıkarıldı

Bir servisin tarihi değiştiğinde serinin diğer periyotlarını taşıyan katman kaldırıldı; modül
artık yalnızca kaynak servis bağlantısını (`parent_id` / `child_ids`) ve tekrar sihirbazını
taşır. `field.operation.write()` override'ı, tam gün kaydırma yardımcıları, hareketi
bloklamayan ekip/izin kontrolü (`SKIP_TEAM_CHECK_CONTEXT` ve `_check_team_integrity` override'ı)
ve bus toast + chatter uyarısı silindi: çekirdek modülün yazma ve ekip bütünlüğü davranışı seri
kayıtlarında da aynen geçerli. `depends` yalnızca `field_operation` (uyarı akışının `bus`
bağımlılığı düştü).

- Kaldırılan `tests/test_series_shift.py` (9 test) yerine, kaynak servis taşındığında diğer
  periyotların yerinde kaldığını doğrulayan `test_rescheduling_does_not_move_other_periods`
  eklendi.
- Sihirbazdaki `link_to_source` yardım metni, modül README'si, `tr.po` ve POT bu davranışa göre
  güncellendi.

**Doğrulama:** taze demo-less DB'de
`-i field_operation_repeat,field_operation_contract_repeat` +
`-u … --test-tags=/field_operation_repeat,/field_operation_contract_repeat`
→ `0 failed, 0 error(s) of 25 tests` (tek başına `field_operation_repeat`: `of 12 tests`, 9 + 3).
Negatif kontrol: kaldırılan `write()` override'ı base sha'dan geri konunca yalnız
`test_rescheduling_does_not_move_other_periods` kırmızı, kalan 11 test yeşil.

## [field_operation: 19.0.2.9.2] — 2026-11-19

### Batch `write()` / `create()` içi çakışma yakalandı (issue #66)

- **Kök neden:** `_check_team_integrity` rakip aramasında `("id", "not in", checked.ids)`
  kullanıyordu. Constraint çok kayıtlı `write()` / `create()` için tek sefer çalıştığından
  ve tüm batch domain'den dışlandığından, aynı batch içindeki iki çakışan kayıt birbirini
  göremiyordu. Aynı iki kayıt tek tek yazıldığında ikincisi `ValidationError` alıyordu.
  #65 regresyonu değil; ilgili satır o PR'da değişmemiş, base ağaçta da aynı davranış vardı.
- **Düzeltme:** `checked` recordset'i içinde pairwise self-overlap geçişi eklendi
  (ortak personel + çakışan zaman aralığı). Domain'den `not in` kaldırılmadı; kaldırılırsa
  kayıt kendi kendisiyle eşleşir. Hata mesajı tek helper'dan üretiliyor.
- **Regresyon testleri:** `test_13_batch_write_refuses_internal_double_booking` ve
  `test_14_batch_create_refuses_internal_double_booking`.

**Doğrulama:** taze demo'suz DB'de `-i field_operation` + `--test-tags=/field_operation`
→ `0 failed, 0 error(s) of 34 tests`. Negatif kontrol: self-overlap bloğu kapatılınca
yalnız `test_13` / `test_14` kırmızıya dönüyor.

## [field_operation: 19.0.2.9.1] — 2026-11-19

Düzeltme turu: portal PDF indirme ve ekip lideri üyeliği.

- **Portal PDF (`controllers/portal.py`)**: `@http.route` yanlışlıkla `_pdf_filename`
  helper'ının üstündeydi; `/my/operation_detail/<id>/download_pdf` route'u dosya adı üreten
  staticmethod'a bağlanıyor ve `AttributeError` ile 500 dönüyordu. Dekoratör
  `portal_operation_pdf`'e taşındı; indirme yeniden çalışıyor. Regresyon testi:
  `tests/test_portal_pdf.py`.
- **Ekip lideri (`models/field_operation_team.py`)**: `_check_team_leader_in_members`
  constraint'i `super().create()/write()` içinde doğrulandığı için create/write sonrasında
  ekleme yapan `_ensure_leader_in_members` etkisizdi; RPC/import ile "lider var, üye listesinde
  yok" kaydı reddediliyordu. Liderin çalışanı artık gelen `vals`'a eklenerek yazılıyor;
  `tests/test_team_leader_membership.py`.
- **Çakışma kontrolü**: `_check_team_integrity` araması işin zaman aralığıyla sınırlandı;
  kişi servis sayacı partner başına `search_count` yerine tek `_read_group` ile hesaplanıyor.
- **Analiz görünümleri**: `action_field_operation` context'indeki varsayılan measure'lar
  `total_work`'e çekildi; web istemcisi measure'ı context'ten okuduğu için `service_price`
  Head Office dışında varsayılan graph/pivot'ta istenmiyor. Fiyat ölçüsü arch'ta
  `service_group_all` ile kısıtlı kalıyor.
- **Temizlik**: `mail` bağımlılığı manifeste eklendi; `date_localization` artık kopyalanmıyor;
  `create()` gelen `vals` sözlüklerini yerinde değiştirmiyor; README ve bayat yorumlar
  güncellendi; kaldırılan sihirbazın `wizard/__pycache__` kalıntısı silindi.

**Doğrulama:** taze demo'suz DB'de `-i field_operation` + `-u field_operation
--test-tags=/field_operation` → `0 failed, 0 error(s) of 32 tests`. Regresyon testleri:
`tests/test_portal_pdf.py` (route bağlanması + dosya adı), `tests/test_team_leader_membership.py`
(create/write senkronu + çok-kayıtlı `write()`) ve `test_12_default_analysis_measures_...`
(varsayılan graph/pivot measure'ları).

## [field_operation_repeat: 19.0.1.0.0 · field_operation_contract_repeat: 19.0.2.0.0] — 2026-11-18

### Tekrar motoru tek modülde: `field_operation_repeat`

`field_operation` 19.0.2.9.0 ile kendi `service.repeat.wizard`'ını bıraktı; sözleşme tarafı ise
aynı `rrule` motorunun 468 satırlık bağımsız bir kopyasını taşıyordu. Tekrar motoru artık tek
modülde: bu PR sihirbazı sahiplenen `field_operation_repeat`'i ekler ve sözleşme kopyasını
paylaşılan sihirbazın overlay'ine indirir. `field_operation`'a dokunulmaz.

- **`field_operation_repeat` (`19.0.1.0.0`)**: `service.repeat.wizard` modeli + form view +
  `action_service_repeat_wizard` + ACL satırı bu modüle taşındı (kaynak: `field_operation`
  378 satırlık dosyası, `_prepare_operation_values` falsy döndüğünde tarihi atlayan kanca artık
  döngünün içinde). Üstüne kaynak-servis overlay'i (`field_operation_id`, `copy_from_source`,
  `use_source_time`, `link_to_source`, `skip_existing`, `generated_status`, tarih önizlemesi) ve
  seri katmanı eklendi: `field.operation.parent_id` / `child_ids`, `write()` içinde tam gün bazlı
  seri kaydırma (takvim drag & drop dahil, `done`/`cancel` periyotlar donar, çakışmalar bus toast
  + chatter notu ile raporlanır). `depends`: `field_operation`, `bus`.
- **`field_operation_contract_repeat` (`19.0.2.0.0`)**: `service.contract.repeat.wizard` modeli ve
  468 satırlık kopya sihirbazı kaldırıldı; modül `service.repeat.wizard`'ı `contract_id`
  kaynağıyla genişletir (206 satır) ve `depends`'e `field_operation_repeat` ekler.
  `security/ir.model.access.csv` düşürüldü (yetki paylaşılan modelden gelir). Sözleşme formundaki
  buton `field_operation_repeat.action_service_repeat_wizard` aksiyonunu `default_contract_id`
  context'iyle çağırır. Sihirbaz içinde sözleşme elle seçildiğinde alanları dolduran `onchange`
  eklendi (required alanlar boş kalıyordu).

**Doğrulama:** temiz demo-less DB'lerde
`-i field_operation_repeat` + `-u field_operation_repeat --test-tags=/field_operation_repeat`
→ `0 failed, 0 error(s) of 20 tests`;
`-i field_operation_contract_repeat` + `-u … --test-tags=/field_operation_contract_repeat`
→ `0 failed, 0 error(s) of 13 tests`.
Eski ağaçtan (`field_operation` sihirbazı kuruluyken) yeni ağaca `-u` provası: rc=0, eski model
ve view/action kayıtları temizleniyor, üç modül de yeni sürümlerinde.

## [field_operation: 19.0.2.9.0] — 2026-11-18

### Tekrarlı servis sihirbazı (`service.repeat.wizard`) modülden kaldırıldı

Tekrarlı iş üretimi suite'te iki yerden yapılabiliyordu: bu modüldeki `service.repeat.wizard`
ve `field_operation_contract_repeat`'in sözleşme tabanlı `service.contract.repeat.wizard`'ı.
Planlama sözleşme tarafından yürüdüğü için çekirdekteki sihirbaz kaldırıldı; böylece
`dateutil.rrule` bağımlılığı da bu modülden çıktı.

- **Silinen dosyalar:** `wizard/__init__.py`, `wizard/service_repeat_wizard.py`,
  `wizard/service_repeat_wizard_view.xml`, `tests/test_service_repeat_wizard.py`.
- **Manifest / import:** `data` listesinden sihirbaz görünümü düşürüldü, `__init__.py`'den
  `from . import wizard` kaldırıldı; sürüm `19.0.2.8.1` → `19.0.2.9.0`.
- **Güvenlik:** `security/ir.model.access.csv`'den `model_service_repeat_wizard` satırı silindi.
- **UI:** `field.operation` formundaki "Repeat Service" butonu (tek tüketicisi olduğu
  `action_service_repeat_wizard` ile birlikte) kaldırıldı.
- **Korunanlar:** `group_field_operation_recurring` grubu ve Ayarlar'daki anahtarı yerinde;
  `field_operation_contract_repeat` aynı grubu kendi sihirbazında (ACL + buton) kullanıyor.
- **Veri:** `migrations/19.0.2.9.0/post-migration.py` tek seferlik temizlik yapar: modelin
  `ir_model` / `ir_model_fields` satırları, 32 alan + 27 selection xmlid'i, `ir_ui_view`,
  `ir_act_window`, `ir_model_access` kayıtları ve boş `service_repeat_wizard` tablosu düşer.
  `ir.model.unlink()` yerine düz SQL kullanılıyor: o yöntem modül yüklemesinin ortasında
  registry'yi yeniden kurar, model ise bu aşamada registry'de zaten yok.
- **Test:** sihirbazın 3 testi silindi, yalnız sihirbazı kapsayan `test_09` (UTC saklama)
  `test_field_operation.py`'den çıkarıldı ve kalanlar `test_09`–`test_11` olarak yeniden
  numaralandı. Suite 29 → 25 test.
- **i18n:** yalnız sihirbaza ait 64 entry `field_operation.pot` ve `tr.po`'dan düşürüldü.
- **Doküman:** README §1 (özellik), §3 (model + aksiyon tabloları), §8 (test sayıları), §9.

**Doğrulama:**

- **Upgrade yolu (temiz DB):** önceki sürüm (19.0.2.8.1) ağacıyla `-i field_operation`, sonra
  yeni ağaçla `-u field_operation --test-tags=/field_operation`: `0 failed, 0 error(s) of 25 tests`;
  migration logu 4 kaydı + modeli (32 alan) + tabloyu sildi.
- **Temiz kurulum:** yeni ağaçla `-i field_operation --test-tags=/field_operation`:
  `0 failed, 0 error(s) of 25 tests`, modül `19.0.2.9.0`.
- **Kalıntı kontrolü (her iki DB):** `ir_model`, `ir_model_fields`, `ir_ui_view`, `ir_act_window`,
  `ir_model_access`, `ir_model_data` ve `service_repeat_wizard` tablosu için sihirbaz adı geçen
  satır sayısı **0**.

## [field_operation_geolocation_board: 19.0.1.1.0] — 2026-11-18

### Panodaki canlı konum balonundan pil satırı düşürüldü

`field_operation_geolocation` 19.0.1.8.0'da `battery_level` alanını kaldırdı; pano hâlâ
`self.battery_level` okuyordu, yani modül kurulu bir veritabanında canlı konum balonu
`AttributeError` ile düşerdi.

- `_board_live_info()` sözlüğünden `"battery"` anahtarı çıkarıldı.
- `day_board_map.js` `_livePopup()` artık yalnız "N dakika önce" yazıyor; `Battery`
  çevirisi `tr.po`'dan düşürüldü.
- Test `test_live_position_is_reported_when_present` artık pil alanını yazmıyor/iddia
  etmiyor; kalan iddialar (canlı nokta, `minutes_ago`, `_live_positions`) duruyor.

**Doğrulama:** `-u field_operation_geolocation_board --test-tags=/field_operation_geolocation_board`
temiz demo-less DB'de `0 failed, 0 error(s) of 22 tests`; negatif kontrolde (panonun önceki
`_board_live_info()` gövdesi, yani `self.battery_level`) aynı test `AttributeError` ile
düşüyor.

## [field_operation_geolocation: 19.0.1.8.0] — 2026-11-18

### `battery_level` telemetrisi kaldırıldı (takım alanı, geçmiş kolonu, harita etiketi)

Pil seviyesi hiçbir karara girmiyordu: tek tüketicisi çoklu konum haritasındaki
`(Bat: %N)` etiketiydi. Tarayıcı tarafındaki `navigator.getBattery()` API'si sahadaki
telefonların çoğunda yok, bu yüzden veritabanına ulaşan değer sabit bir sayıydı; alan
kaldırıldı.

- **Model:** `field.operation.team.battery_level` ve `team.location.history.battery_level`
  silindi. `action_show_team_locations()` harita işaretçisine artık yalnız takım adını yazıyor.
- **Uç nokta:** `/field_team/update_gps` gövdedeki `battery_level` anahtarını okumuyor;
  eşik/kırpma yardımcısı (`_clamp_battery_level`) kaldırıldı. Güncellenmemiş istemciler
  anahtarı göndermeye devam edebilir, istek başarısız olmaz.
- **Tarayıcı:** `gps_tracking.js` içindeki `getBatteryLevel()` yardımcısı ve her ping'de
  yapılan `navigator.getBattery()` çağrısı kaldırıldı; `team.location.history` liste
  görünümünden kolon düşürüldü, i18n'den `Battery %` / `Battery Level` başlıkları çıkarıldı.
- **Veri:** `migrations/19.0.1.8.0/post-migration.py` iki kolonu `DROP COLUMN IF EXISTS` ile
  düşürür (katalog işlemi; geçmiş tablosu yeniden yazılmaz, satırlar yerinde kalır).
- **Doküman:** `README.md` (§1, §3, §5, §6, §8) ve sürüm `19.0.1.7.0` → `19.0.1.8.0`.

**Not:** bu değişiklik PostgreSQL'in `could not serialize access due to concurrent update`
hatasını çözmez. O hata Odoo 19'un `REPEATABLE READ` izolasyonundan gelir ve `retrying()`
ile 5 denemeye kadar tekrar edilir; aynı takım satırına aynı anda iki GPS ping'i düştüğünde
log'a bir `ERROR` satırı yazılır, istek ise tekrar denemede başarılı olur. Satır çakışması
kolon sayısıyla ilgili değildir.

**Uyarı:** `field_operation_geolocation/security/security.xml` kategori olarak
`field_operation.module_category_saha_operation` xmlid'ine başvurur. Bu kayıt 19.0.2.5.0'da
yok; modülü tek başına (`-u field_operation_geolocation`) güncellemek registry'yi
`External ID not found` ile düşürür. `field_operation` ile birlikte güncellenmeli.

**Doğrulama:**

- **Sentetik upgrade (temiz DB):** önceki sürüm (19.0.1.7.0) ağacıyla `-i`, sonra yeni
  ağaçla `-u field_operation_geolocation --test-tags=/field_operation_geolocation`:
  `0 failed, 0 error(s) of 60 tests`; yeni test
  (`TestGpsTrackingEndpoints.test_update_gps_ignores_the_removed_battery_field`) koştu.
- **Negatif kontrol:** aynı yeni test, alan hâlâ duran eski ağaçta `1 failed, 0 error(s) of
  1 tests` — `AssertionError: 'battery_level' unexpectedly found ... the battery telemetry
  field is back on the team model`. Test vakum değil.
- **Veri (müşteri kopyası):** `uzman_v19_test` (596 MB, modül 19.0.1.6.1) kopyası üzerinde
  `-u field_operation,field_operation_geolocation`: iki kolon düştü, `ir_model_fields`'ta
  `battery_level` **0** kayıt, **38 takım ve 360 geçmiş satırı** korundu, registry sorunsuz
  açıldı (`Modules loaded`), `latest_version` = `19.0.1.8.0`.

## [field_operation_contract: 19.0.1.3.0] — 2026-11-17

### Üretim güvenliği: lead-time, idempotency, hata izolasyonu, önizleme

- **Lead-time:** Periyodik sipariş ve operasyonlar artık servis tarihinden
  **7 gün önce** (varsayılan) üretiliyor; sahada planlama için süre kalıyor.
  Servis tarihi (`start_date`, `date_order`) değişmiyor. Şirket bazlı
  `contract_generation_lead_days` (1–30) Settings → Field Operation'dan set
  edilir; gıcık müşteri için sözleşme üzerinde `generation_lead_days` (0 =
  şirket değeri) ile override edilir.
- **Idempotency:** `sale.order` üzerinde `contract_period_start` +
  `UNIQUE(service_contract_id, contract_period_start, partner_shipping_id)`,
  `field.operation` üzerinde `contract_line_id` +
  `UNIQUE(contract_line_id, start_date)`. Aynı dönem/satır ikinci kez
  üretilemez; eski (dönemsiz) kayıtlar `date_order` / `contract_id + start_date
  + subject` üzerinden tanınıp atlanır.
- **Hata izolasyonu:** Her sözleşme kendi savepoint'inde üretiliyor; bozuk bir
  sözleşme hata mesajını chatter'a yazıp kitabın geri kalanını durdurmuyor.
  Önceden tek hata bütün çalıştırmayı düşürüyordu.
- **Önizleme:** `action_recurring_process(dry_run=True)` ve formdaki
  **Preview (nothing written)** butonu, hiçbir kayıt yazmadan üretilecek
  sipariş/operasyon sayısını ve tutarı gösteriyor.
- **Migration:** `19.0.1.3.0/pre-migration.py` mevcut mükerrer belgeleri
  **raporlar, silmez**.
- **Cron:** Davranış değişmedi (6 saatte bir, `action_recurring_process`);
  doğrulama koşuları `--max-cron-threads=0` ile yapıldı.

**Doğrulama:** `-u field_operation_contract --test-tags=/field_operation_contract`
→ **82 test, 0 failed, 0 error** (73 eski + 9 yeni). Negatif kontroller: lead
mantığı geri alınınca 3, idempotency+dry-run geri alınınca 4, savepoint
geri alınınca 1 test kırmızıya döndü. Gerçek veri provası (`t_uzman50`, uzman
2026-11-11 yedeği, 175 modül): upgrade `19.0.1.2.0 → 19.0.1.3.0` rc 0, 0 error;
dry-run 63 vadesi gelmiş sözleşmede **11 sipariş + 19 operasyon, 401.200 TL**
raporladı ve hiçbir kayıt yazmadı (613→613 SO, 576→576 operasyon); migration
raporu veride **7 mükerrer sipariş grubu + 2 mükerrer operasyon grubu** buldu.

## [field_operation_contract: 19.0.1.2.0] — 2026-11-17

### Periyodik sözleşme çekirdeği: dönem ilerletme ve satır bazlı plan

- **Header/line dönem ilerletme:** `last_date_processed`, artık işlem gününün
  içinde bulunduğu dönem yerine `next_period_date_start`'tan hesaplanan dönem
  sonuna yazılıyor. Cron geciktiğinde dönem atlanmıyor; her çalışmada bir dönem
  ilerliyor. `end` üretim tipi ve `monthlylastday` kuralı da dönem atlamıyor.
- **Satır bazlı tekrar:** Aylık/3 aylık/tek seferlik satırlar aynı sözleşmede
  farklı lokasyonlarla çalışabiliyor; her satır kendi dönem sonundan ilerliyor.
- **Wizard:** Yalnızca periyodik sözleşmeler için; ürün, miktar, lokasyon ve ilk
  servis tarihi doğrulanıyor. Kaynak teklif sözleşmeye dönüşünce kapatılıyor
  (`cancel`) ve tekrar confirm/fatura edilmesi sunucu tarafında engelleniyor.
- **Kaynak teklif / üretilen sipariş ayrımı:** `generated_sale_ids` artık
  `order_types='contract'` kaynak teklifi saymıyor; smart button ve portal
  yalnızca dönemsel siparişleri gösteriyor.
- **UI:** Onaylı sözleşmede başlık alanları ve satırlar kilitli; hesaplanan
  tekrar tarihleri/sayaçları salt okunur; satır listesine servis tipi ve vergi
  kolonları eklendi.
- **Testler:** `tests/test_line_recurrence.py` (4 test) ve güncellenen mevcut
  testlerle `-u field_operation_contract --test-enable` → 73 test, 0 hata.
- **Not:** Düzensiz/çağrı bazlı işler contract kapsamı dışında; satış → servis
  → fatura akışında kalır.

## [field_operation_geolocation_board: 19.0.1.0.0] — 2026-11-12

### Dispeçer için "Günün Rotaları" panosu (yeni opsiyonel modül)

- `field_operation_geolocation` üzerine opsiyonel köprü modül; `auto_install=False`,
  Apps > Update Apps List sonrası elle kurulur. `soft_web_map` bağımlılığı vardır:
  Leaflet `soft_web_map.assets_leaflet` lazy bundle'ından gelir, karo ayarları
  `soft_web_map.tile_url` / `soft_web_map.copyright` parametrelerinden okunur.
  Kurulumda `soft` ağacı da `--addons-path`'te olmalıdır.
- Pano: takım başına renkli kapalı rota döngüsü, numaralı duraklar, ev/depo/şirket
  başlangıç noktası ve 45 sn'de yenilenen canlı takım konumu; sağ panelde takım
  listesi, arama, Sadece canlı / Rota kaydedilmemiş / Konumsuz filtreleri, solo mod.
- Veri `field.operation.team._day_board_data` / `_live_positions` üzerinden gelir
  (`/field_operation_geolocation_board/day_board` ve `/live` jsonrpc uçları); yalnız
  `field_operation.service_group_all` (Head Office) grubuna açıktır ve kullanıcının
  şirketleriyle sınırlıdır. `field.operation.team` üzerinde kayıt kuralı olmadığı
  için şirket kapsamı ayrıca `company_id in companies` ile uygulanır.
- Rota sırası plan sihirbazıyla aynı kaynaktan gelir: geolocation >= 19.0.1.8.0'da
  `field.operation._day_operations_for_team`; 19.0.1.7.0'da aynı
  sequenced/unsequenced sıralamasını yapan `_board_legacy_day_operations`.
- Pano salt-okunur; takım kartındaki kalem mevcut günlük plan sihirbazını açar.
- Testler: `field_operation_geolocation_board/tests/test_day_board.py` (22 test; 1
  skip, geolocation 19.0.1.7.0'da ortak helper yok) — sıra, geometri, renkler, canlı
  konum, şirket kapsamı, yetki ve plan sihirbazıyla parite.

**Doğrulama:** `-i field_operation_geolocation_board` (temiz, demo'suz db; çekirdek +
saha + soft/soft_web_map addons-path) RC 0; ardından
`-u field_operation_geolocation_board --test-tags=/field_operation_geolocation_board`
→ 0 failed, 0 error(s) of 22 tests (1 skipped). Aynı sonuç `kervan_v19` kopyasında da
alındı; `web.assets_backend`/`web.assets_web_dark` bundle'ları derleniyor,
`_day_board_data` çıktısı strict JSON.

## [field_operation_gantt: 19.0.1.2.0] — 2026-11-09 — 6806c3e

### Planlama jestleri (soft_gantt 19.0.1.3.0)

- `group_total="total_work"` ile ekip satırı planlanan işin toplamını gösteriyor
  (`Total Work`); `cell_create="1"` ile boş hücreye çift tıklama iş formunu
  hücrenin tarihleriyle açıyor.
- `decoration-danger` (iptal) ve `decoration-warning` (taslak) durum renklerine
  ek halka olarak eklendi. README'de soft_gantt test sayıları güncellendi
  (31/169 → 40/214).

## [field_operation: 19.0.2.8.1] — 2026-11-08

### Ekip üyeleri alanı: serbest metinden hızlı personel oluşturma kapandı

- `field.operation.team` formunda ve listesinde `team_members_ids`
  (`many2many_tags_avatar`), autocomplete'e yazılan isimden **`Create "<isim>"`**
  ile yeni `hr.employee` açabiliyordu: hızlı oluşturma `hr.employee.name_create`
  çağırıyor ve İK ana verisine yalnız adı dolu bir personel kaydı düşüyordu. Saha
  ekibi ekranı personel giriş noktası değil; personelin İK'da açılmış olması gerekir.
- Alanın option'ları `{'color_field': 'color', 'no_quick_create': True}` oldu (form +
  list). `no_quick_create`, `many2many_tags` option'larından yalnız metinden hızlı
  oluşturmayı kapatır; **"Create and edit..."** açık kalır, yani kullanıcı personeli
  tam `hr.employee` formundan (zorunlu alanlarla) açmaya devam eder.
- `no_create: True` bilinçli olarak kullanılmadı: o seçenek "Create and edit..."
  yolunu da kapatıyor; bu ekranın personel açmak için tek yol olduğu kurulumlarda
  işi kilitlerdi.
- Testler: `field_operation/tests/test_team_members_quick_create.py` (2) — yayımlanan
  form ve list arch'ında `team_members_ids` için `no_quick_create=True` var ve
  `no_create` yok; `color_field` korunuyor.

## [field_operation: 19.0.2.8.0 · field_operation_worker: 19.0.1.2.0 · field_operation_stock: 19.0.1.1.0 · field_operation_agreement: 19.0.1.2.0 · field_operation_machine: 19.0.1.2.0] — 2026-11-05

### Saha personeli güvenliği: okuma/yazma kuralı ayrıldı, para alanları ofise kısıtlandı

Mobil PWA'nın `sudo()` yükseltmeleri kaldırılabilmesi için worker profilinin
sınırları netleştirildi.

- **Kayıt kuralı ikiye ayrıldı:** `rule_service_worker` artık yalnız **okuma**
  (kendi işleri, draft hariç tüm statüler: planned/progress/done/cancel); yeni
  `rule_service_worker_write` **yazma**yı açık akışla sınırlıyor
  (planned/progress). Önceden kapanan iş worker için tamamen görünmezdi ve mobil
  API bunu `sudo()` ile eziyordu; artık mobil geçmiş kuralın kendisinden geliyor,
  kapanmış işe yazma isteği sunucuda `AccessError` alıyor.
- **Para/maliyet alanları `groups=` ile ofis grubuna kısıtlandı:**
  `field.operation.service_price` (müşteri portalı için `base.group_portal` da
  dahil), stok maliyet toplamları + sarf satırı `unit_price`/`subtotal`,
  sözleşme `total_amount`, makine bakım `labor_cost`/`parts_cost`/`total_cost`
  ve yedek parça `unit_price`/`subtotal`. Worker bu alanları `fields_get`'te
  görmez, doğrudan RPC okuması `AccessError` alır.
- **Testler:** `field_operation`'da yeni `test_worker_security.py` (okuma/yazma
  kapsamı + fiyat alanı), worker modülünde kapalı iş yazma reddi,
  stock/agreement/machine modüllerinde maliyet alanı erişim testleri.
- **Doküman:** field_operation, worker, stock, agreement, machine ve map
  README'lerindeki kural/güvenlik notları güncellendi.

**Koordinasyon:** mobil PWA (`apps/saha_mobil/field_operation_mobile`) ayrı
depoda; oradaki `sudo()` fallback'leri kaldırıldı ve "önce imza, sonra Tamamla"
akışı bu kurallara göre güncellendi (1.2.0).

## [field_operation: 19.0.2.7.0 · field_operation_attendance: 19.0.1.1.0 · field_operation_pest: 19.0.1.1.2 · field_operation_contract: 19.0.1.1.0 · field_operation_contract_repeat: 19.0.1.0.0 · field_operation_forms: 19.0.1.2.0 · field_operation_geolocation: 19.0.1.7.0] — 2026-11-05

### Yapısal inceleme turu: suite testleri, ölü kod, ikon ve lint kapısı

Sürüm etiketleri **bilinçli olarak değiştirilmedi** (önceki inceleme turlarında olduğu gibi);
yayına alma açık bir `-u` ile yapılır.

- **Suite testleri yeşil (P1):** `field_operation_attendance` test sınıfı `setUp`'ta
  `res.company` yaratıyordu ama `at_install` etiketliydi. Odoo 19 registry'yi modül modül
  kurduğu için, `sale_stock`'un zorunlu `res.company.security_lead` alanı henüz registry'de
  yokken INSERT üretiliyor ve tüm 33 test NOT NULL ihlaliyle düşüyordu (tam suite: 33 error).
  Sınıf `post_install`'a alındı; `machine`/`stock`/`whatsapp` testleriyle aynı desen.
  Etiketin nedeni test dosyasında yorumla belgelendi.
- **Ölü kod (P2):** `field_operation_pest/views/field_product_view.xml` manifest'te yoktu ve
  var olmayan `field.product` modeline view tanımlıyordu; silindi. `picking_type_id` üzerindeki
  yorumlu `compute`/`default`/`domain`/`precompute` satırları kaldırıldı.
- **Çift alan tanımı (P2):** `field_operation_pest`, `field_operation_forms`'un zaten tanımladığı
  `service_type_id`/`service_type` alanlarını (biri `readonly=True`, pest'te `readonly=False`)
  yeniden tanımlıyordu; pest kopyaları kaldırıldı, alan tek yerde kaldı.
- **Eksik ikon (P3):** `field_operation_contract_repeat/static/description/` altına
  `field_operation_contract`'ın `icon.png` + `icon.svg` dosyaları eklendi.
- **Ruff/format kapısı (P1):** pre-commit'in pinlediği ruff 0.13.0 + repo config artık temiz:
  E501 (bir satır), 3 × UP031 (% biçimlendirme → f-string) düzeltildi, 2 dosya formatlandı.
- **SQL kuralı (P3):** migration'lardaki 4 ve testteki 1 ham `cr.execute` çağrısı
  `odoo.tools.SQL` ile sarıldı (AGENTS.md: ham SQL yerine `odoo.tools.SQL`).
- **Doküman (P3):** README modül tablosuna eksik `field_operation_forms_ext`,
  `field_operation_machine` ve `field_operation_report` satırları eklendi; PDF başlığındaki
  son `t-esc` `t-out`'a çevrildi (README kural #3).
- **Kırılgan PDF testleri (P1):** `field_operation_forms` test_13 ve
  `field_operation_grease_duct` test_07 gerçek wkhtmltopdf çalıştırıyordu; binary, açık test
  işlemi içinde rapor asset'lerini HTTP üzerinden çekmeye çalışınca suite **asılı kalıyordu**
  (headless ortamda tekrar üretildi). İki test artık `_run_wkhtmltopdf`'i mock'luyor ve
  report tanımı + HTML render'ı ayrı testlerde doğrulanıyor; çalışma süresi test başına
  saniyelerden milisaniyeye indi.

**Ölçüm:** 23 modül tek DB'de kuruldu (99 modül, demo yok, kurulum uyarısız). Tam suite:
**374 test, 0 failed, 0 error** (6.5 dk → ~1 dk; öncesi: 33 error + asılı PDF testi).
`ruff check` + `ruff format --check` (pinned 0.13.0) takip edilen dosyalarda temiz.

## [field_operation: 19.0.2.7.0 · field_operation_holiday: 19.0.1.1.0] — 2026-11-05

### `hr_holidays` çekirdekten çıktı: izin kontrolü artık `field_operation_holiday`'de

`field_operation` çekirdeği izin kontrolünü kendi içinde tutuyordu; bu yüzden modülü kurmak
`hr_holidays`'i de getiriyordu. İzin ↔ saha köprüsünün kendi modülü (`field_operation_holiday`)
zaten vardı, bağ artık oraya taşındı.

- **Çekirdek `hr_holidays` bağımlılığı kaldırıldı:** `field_operation/__manifest__.py` yalnız
  `base, base_geolocalize, hr, portal` üzerine kuruluyor. `_check_team_integrity` çakışma
  kontrolüne devam ediyor, izin tarafı `_check_leave_conflicts` **kancasına** alındı: çekirdekte
  gövdesi boş, `hr.leave` adı geçmiyor.
- **Kanca `field_operation_holiday`'de dolduruluyor** (`models/field_operation.py`): onaylı
  izinler tek sorguda (`hr.leave.search`) okunur, kayıt tarihleriyle kesiştirilir, çakışmada aynı
  `ValidationError` mesajı fırlar. Toplu davranış korunuyor: batch kaç kayıt olursa olsun **tek**
  izin sorgusu.
- **İzin görevleri (marker) denetim dışı kalıyor:** `field_operation_holiday`'nin
  `_check_team_integrity` override'ı `service_type_id.type == 'leave'` kayıtlarını atlamaya devam
  ediyor. Bu şart: marker'ın personeli tanımı gereği izinli, ayrıca izin senkronu kendi ürettiği
  işle çakışıp patlardı (gerçek servis + izin çakışması hâlâ reddediliyor, `test_05`).
- **Testler taşındı + boşluk kapatıldı:** `test_02_leave_conflict_raises_validation_error`
  çekirdekten `field_operation_holiday`'e geçti (`test_08`, aynı iddialar: tek sorgu, mesajda
  personel + izin türü). Çekirdekte kalan çakışma yarısı hiç test edilmiyordu; yeni
  `test_12_double_booking_a_person_is_refused` çift rezervasyonu (`hr_holidays` kurulu değilken)
  sabitliyor. Çekirdek testleri `02`–`12` olarak yeniden numaralandı (12 test).
- **i18n:** çakışma mesajının `msgid`'i `field_operation/i18n/{tr.po,field_operation.pot}`'dan
  çıkarılıp holiday dosyalarına taşındı; Türkçe çeviri ("… izinli/raporlu … atanamaz.") korundu.
- **Doküman:** kök README, `field_operation/README.md` (bağımlılık tablosu + çakışma maddesi,
  sürüm etiketi `19.0.2.4.0` → `19.0.2.7.0`) ve `field_operation_holiday/README.md` (izin kontrolü
  bölümü, 7 → 8 test) güncellendi.

**Uyarı:** çekirdek `hr_holidays` olmadan kurulabildiği için, `field_operation_holiday` **kurulu
değilse** izin çakışma kontrolü yoktur (bilinçli takas). Saha suite'i bu modülle birlikte kurulmalı.

**Doğrulama:** temiz DB (`t_fo_final`, demo yok): `-i field_operation` → `field_operation=installed`,
**`hr_holidays=uninstalled`**, `field_operation_holiday=uninstalled`; ardından
`-u field_operation --test-tags /field_operation` → `0 failed, 0 error(s) of 24 tests`
(12'si çekirdek dosyasından). `-i field_operation_holiday` + `--test-tags /field_operation_holiday`
→ `0 failed, 0 error(s) of 8 tests` (yeni `test_08` dahil). `pre-commit` temiz.

## [field_operation_whatsapp: 19.0.1.1.0 · field_operation_forms_ext: 19.0.1.1.0] — 2026-11-05

### WhatsApp: yerel numara düzeltmesi + kırmızı testler (inceleme turu)

`field_operation_whatsapp` incelemesinin (bkz. `field_operation_whatsapp_inceleme_2026-11-04.md`)
onaylanan maddeleri uygulandı. Sürüm etiketleri **bilinçli olarak değiştirilmedi**; yayına alma
yine açık bir `-u` ile olur.

- **Yerel formatlı telefon numarası (P1):** `_clean_phone_number` artık yalnız `\D` temizliği
  yapmıyor. `0...` ile saklanan numaraya partner/şirket ülkesinin kodunu ekliyor
  (`0530 515 81 42` → `905305158142`), `00...` ve `+90...` biçimlerini olduğu gibi bırakıyor.
  Ölçüm: canlı veride dolu `contact_mobile` kayıtlarının **%47'si** (5.569/11.810) yerel formatta;
  eskiden bu gönderimler `phone=0530...` linkiyle açılıyor ve WhatsApp "geçersiz numara" diyordu.
- **Servis formunda rapor kutusu (P1):** `include_report` yalnız `field.operation` için görünür
  (`res_model != 'field.operation'` → gizli). Önceden forms'ta işaretlenince mesaj hiç açılmadan
  `UserError` düşüyordu (rapor üretimi `field.operation` dışını reddediyor).
- **Kırmızı testler (P1):** `field_operation.contact_mobile` artık `related="contact_id.phone"`
  ve `readonly=True` (commit `7c72cc4`) olduğu için fixture'lar o alana yazamıyordu; 3 test
  düşüyordu. Fixture'lar numarayı `contact_id` üzerinden kuruyor, `_logs()` işlem parametresi alıyor.
  Yerel/uluslararası numara ve şablon ACL'i için 4 yeni test eklendi (23 → 27).
- **Şablon ACL'i (P2):** `service_group_user` şablonlarda 1/1/1/1 idi — kod yorumu "read-only"
  diyordu, 6 hazır şablon silinebiliyordu. Artık kullanıcı 1/0/0/0, yönetici 1/1/1/1.
- **i18n (P2):** `tr.po`'da boş kalan altı kullanıcı-görür metin dolduruldu (rapor hataları,
  "WhatsApp opened for …" chatter notu, "Record"/"Company"/"Field Operations" filtre etiketleri).
- **`field_operation_forms_ext` (P1, komşu):** testi whatsapp kuruluyken düşüyordu
  (`action_message_send` görünümlerde YOK diye assert ediyordu, whatsapp tam o butonu ekliyor).
  Test artık iki durumu da doğruluyor; manifest açıklaması ve README'deki bayat "whatsapp henüz
  hazır değil" notu düzeltildi.
- Manifest `sequence`: `120` (disinfect ile aynıydı) → `127`.

**İnceleme dönüşü (base 19.0 + iki not):**

- Dal `19.0`'a getirildi (`origin/19.0` merge). Tek çakışma `CHANGELOG.md`'ydi; iki bölüm de korundu
  (whatsapp 2026-11-05 üstte, grease/holiday 2026-11-04 altta). PR base `main` → **`19.0`**.
- **Ülke kodu kaydın kendi ülkesinden:** `partner_id` → `customer_id` → `contact_id` → `address_id`,
  ancak o zaman şirket ülkesi. Servis formunda `partner_id` olmadığı için eskiden her forms kaydı
  şirket ülkesine düşüyordu (Almanya müşterisi + `030 12345678` → `phone=903012345678`); artık
  `phone=493012345678`. Ülke hiç bilinmiyorsa numara **hiç değiştirilmiyor** (`0530…` → `0530…`),
  çünkü kod eklemek tahmin olurdu.
- Fallback testi ikiye ayrıldı: `test_the_phone_falls_back_to_the_service_address` artık eşitlik
  kontrolü yapıyor (`0212 111 22 33`), partner fallback'i ayrı kayıtla sabitlendi; ülke için
  `test_the_country_comes_from_the_record` eklendi.
- **`field_operation_forms` bağımlılığı kaldırıldı:** buton yalnız `field.operation` formunda.
  Modülden `models/field_operation_forms.py`, `views/field_operation_forms_view.xml` ve
  `tests/test_field_operation_forms_button.py` çıktı (6 test); `field.operation` o modüle bağımlı
  olmadığı için whatsapp artık servis formu kurulmayan veritabanlarında da kuruluyor.
  `field_operation_forms_ext` testi de geri alındı: servis formunda `action_message_send` **hiç**
  yok, whatsapp kurulu olsa da (eskiden "kuruluysa 1 tane" kontrolü vardı).
- **Test sayısı:** whatsapp 29 → 23 (6 servis-formu buton testi gitti, 5 yeni test kaldı).

**Doğrulama:** temiz DB (`createdb wa5_clean`, demo yok) üzerinde iki koşu:
`-i field_operation_whatsapp --test-tags /field_operation_whatsapp` → `0 failed, 0 error(s) of 23 tests`
ve kurulum sonrası `ir_module_module`: `field_operation=installed`, **`field_operation_forms=uninstalled`**
(bağımlılığın gerçekten gittiğinin kanıtı). Ardından `-i field_operation_forms_ext` →
`0 failed, 0 error(s) of 5 tests` (whatsapp kuruluyken servis formunda buton yok). `pre-commit` temiz.

## [field_operation_grease_duct: 19.0.1.0.0 · field_operation_holiday: 19.0.1.0.0] — 2026-11-04

### İki yeni modül: yağlı kanal sertifikası + izin → saha işi köprüsü

**`field_operation_grease_duct`** — yağlı kanal (davlumbaz/kanal) temizliğinde çıktı sertifikanın
kendisi: formda girilen ölçümler serbest metin değil, kendi alanlarında tutuluyor ve sertifika
PDF'inde değer olarak basılıyor.

- `field.operation.grease.duct.line` — tip (davlumbaz / dikey kanal / yatay kanal / filtre / diğer),
  adet, metre, not
- `field.operation.forms` üzerine: `grease_duct_ids`, `grease_duct_no` (`field.grease` sequence,
  `GRD-<yıl>-` + 4 hane; yalnız servis tipi `grease_duct` olan formlara atanır), `grease_access_status`
  (tam/kısmi/erişim yok), `grease_access_note`, `grease_next_cleaning_date`, `grease_total_length`
  (satır toplamı, compute)
- `field.operation.type.type` seçimine `grease_duct`; alanlar yalnız bu tipte görünür (disinfect/pest
  kalıbı: `selection_add` + `service_type` ile görünürlük)
- Sertifika: `field.operation.forms` üzerinden yazdırılır — müşteri/adres, teknisyenler
  (`person_ids`), ölçüm tablosu + toplam metre, erişim durumu/notu, `solution`, sonraki temizlik,
  personel ve müşteri imzaları
- ACL `forms_user`/`forms_manager` (satır silme yöneticide), kayıt kuralları ekip + şirket bazlı
- **Ortam notu:** PDF üst bandı (firma adı/logo) bu kurulumda hiçbir raporda basılmıyor — fatura
  PDF'i de aynı; şablon `field_operation_forms.external_forms`'u olduğu gibi kullanıyor, düzeltme
  paperformat/logo tarafında ayrı bir iş
- Sertifika şablonu `tr.po` ile Türkçe basılıyor (müşterinin dili neyse o; test edildi)

**`field_operation_holiday`** — `hr.leave` `validate` durumuna geçtiğinde iznin **her günü** için
`field.operation` üretir; böylece planlamada personelin o gün izinli olduğu görünür.

- Görev içeriği: `subject` "İzinli: PERSONEL (İZİN TÜRÜ)", `description` izin aralığı,
  `person_ids`, `leave_id`, `status=planned`, servis tipi **İzinli** (`type=leave`, veri kaydı
  `operation_type_leave`)
- Gün bazlı kesim iznin gerçek saatleriyle: 08:00-17:00 izin → her gün 08:00-17:00 iş
- `write` (state / tarih / personel) değişiminde yeniden senkron; iptal veya onaydan geri alma
  işleri siler; izin silinince `leave_id` `ondelete="cascade"` ile işler de gider
- İşler `sudo()` ile üretiliyor: izni onaylayan İK'nın `field.operation` yazma yetkisi olmasa da
  akış çalışsın (saha personeli ACL'i yalnız okuma: `access_field_operation_field_worker`)
- `_check_team_integrity` devralındı ve **yalnız kendi ürettiği izin işleri** denetim dışı
  bırakıldı; izinli personele gerçek servis açılmaya çalışılırsa mevcut `ValidationError` hâlâ
  fırlıyor (test_05 bunu sabitliyor)
- Görünüm: arama görünümüne **Leaves** filtresi + `is_leave_marker`; formda `leave_id` (ofis
  grubuna görünür); izin işlerinde `partner_id` ve `team_id` zorunluluğu kaldırıldı
- **Tuzak:** `field.operation.type.name` çevrilebilir değil (`translate` yok), bu yüzden servis tipi
  adı doğrudan "İzinli" yazıldı

Testler: 6 + 6 (`post_install` etiketli), `uzman_v19_test` klonunda kurulum + test + UI kontrolü;
sertifika PDF'i ve izin işlerinin liste/form görünümü gözle doğrulandı.

Modüller `apps/saha_legacy`'den repo köküne taşındı; aynı isim iki addons yolunda kalmasın diye
eski kopyalar silindi (canlı `addons_path` sırasında `apps/saha` önce geliyor).

**İnceleme düzeltmeleri (#35)**

- **İzin günleri artık yerel gece yarısından bölünüyor** (`leave.tz`). Önce `datetime.combine` UTC
  gün sınırı üretiyordu: İstanbul'da 10.11 08:00 → 12.11 17:00 izni "10.11 08:00-24:00 / 11.11
  00:00-24:00 / 12.11 00:00-17:00" yerine UTC bloklarına (yerelde 11:00 → ertesi gün 02:59)
  düşüyordu. `test_01` artık personel takvimi Europe/Istanbul ile **yerel** saat assert ediyor
  (hiçbir görev yerel gece yarısını geçmez, ilk/son görev iznin kendi yerel uçlarını taşır).
- **Taze veritabanında testler yeşil:** `test_06` sertifikayı `tr_TR` ile basıyordu ama dil taze
  kurulumda aktif değil; test artık `res.lang._activate_and_install_lang("tr_TR")` ile çevirileri
  de yüklüyor (aktivasyon tek başına `.po`'yu yüklemiyor). İzin testi kendi `day` birimli izin
  türünü ve Europe/Istanbul takvimini kuruyor — veritabanında bulunan ilk izin türü (taze kurulumda
  "Unpaid leave", `request_unit=half_day`) 3 günlük isteği sessizce 2 güne düşürüyordu.
- **PDF testi ortama bağımlı kırmızı değil:** `ir.actions.report` render'ı `wkhtmltopdf` yoksa
  `skipTest`; HTML assert'leri ayrı testte kalıyor.
- **Ölçüm satırı kuralı create/unlink'i de kapsıyor** (`perm_create`/`perm_unlink=True`), `forms_user`
  artık satır silebiliyor. Kapalı bayrak "o işlemde kural yok" demek olduğu için kullanıcı
  okuyabildiği **her** forma satır ekleyebiliyor, ama yanlış girdiği satırı silemiyordu.
- İzin senkronu oluşturma **ve silme** yolunda `sudo`: onaylayan İK'nın `field.operation`
  yetkisi olmasa da çalışır (`test_07`, sudo geri alınınca kırmızı olduğu doğrulandı).

## [field_operation: 19.0.2.6.0 · field_operation_forms: 19.0.1.2.0 · field_operation_geolocation: 19.0.1.7.0] — 2026-10-30

### Yetkiler tek kategoride: "Saha Operasyonu" (Servis / Formlar / Rota)

Kullanıcı formunda yetkiler modül başına ayrı kutulara dağılmıştı. Ölçüm (`uzman_v19_test`,
`res_groups_privilege`): 7 saha yetkisi 4 yerde — "Field Service Forms" (Field User, All Data,
Field Manager), "Field Operation Route" (User, Manager), "Technical" (Field Operation Technical /
Sale) ve `field_operation`'un ana yetkisi **kategorisiz**.

Core'un deseni referans alındı: bir kategori = bir ürün alanı, içindeki satır = modül, dropdown =
o modülün seviyeleri (İnsan Kaynakları → Çalışanlar / İzin / Filo). Suite'te seviyeler privilege
yapılmıştı, bu yüzden form üç-dört ayrı satır gösteriyordu.

- Yeni kategori `field_operation.module_category_saha_operation` ("Field Operations" / tr: **Saha
  Operasyonu**, sequence 23) — `data/ir_module_category.xml`.
- `field_operation.field_operation_privilege`: ad "Service" (tr: **Servis**), kategoriye bağlandı,
  sequence 10. Dosya artık `noupdate="1"` değil.
- `field_operation_forms`: üç privilege → **tek** `privilege_forms` ("Forms" / tr: **Formlar**,
  sequence 20); Field User / All Data / Field Manager o privilege'ın grupları.
- `field_operation_geolocation`: iki privilege → **tek** `privilege_route` ("Route" / tr: **Rota**,
  sequence 30); User / Manager grupları.
- Eski kayıtlar siliniyor (`_field_operation_forms_drop_legacy_privileges`,
  `_field_operation_geolocation_drop_legacy_privileges`): veri dosyası artık tanımlamadığı kaydı
  silemediği için temizlik install ve `-u` sırasında yapılıyor; grupları hâlâ kullanan bir
  privilege'a dokunmuyor. Boşalan iki kategori de aynı çağrıda kaldırılıyor.
- **Tuzak:** `noupdate` bayrağı `ir_model_data`'da tutulur ve Odoo onu asla geri almaz — dosyadan
  niteliği silmek mevcut DB'de yeniden adlandırmayı çalıştırmıyor (ölçüldü: `-u` sonrası yetki
  "Field Operation" adıyla ve kategorisiz kaldı, 2 test kırmızı). Bu yüzden
  `_field_operation_refile_privilege` fonksiyonu değerleri zorluyor; yalnızca farklıysa yazıyor.
- Gruplar ve yetkiler korunuyor: kullanıcıların mevcut grup atamaları değişmedi, ACL/rule kayıtları
  aynı xml id'leri kullanmaya devam ediyor (yalnızca `privilege_id` hedefi değişti).
- i18n: üç modülün `.pot` dosyası yeniden üretildi; `tr.po`'ya yeni terimler eklendi ("Saha
  Operasyonu", "Yetkiler", "Herkese Açık Çalışan", bir alan yardım metni), kaldırılan iki kategori
  terimi silindi. "Service / Forms / Route" çevirileri (Servis / Formlar / Rota) zaten vardı.
- Testler: `field_operation` +4 (`tests/test_saha_privileges.py`), `field_operation_forms` +3,
  `field_operation_geolocation` +3. Ölçüm: yükseltme sonrası **99 test, 0 failed**; taze kurulumda
  da aynı sayı.
- `Technical` kategorisi yerinde: görünmez teknik yetkiler orada kalıyor.

## [field_operation_gantt: 19.0.1.1.2] — 2026-10-29

### İnceleme (2026-10-29) sonrası: tanıtım ikonu, durum eşlemesi nöbetçi testi, doküman sayıları

Bu tur ürün davranışını değiştirmez: yeni alan, yeni nitelik, yeni ekran yok.

- `static/description/icon.png` eklendi (256×256, `field_operation` ikonunun paleti:
  koyu teal çerçeve, teal/nefti çubuklar, bugün çizgisi). Modül Apps listesinde
  ikonsuz satır değil; önceki turlarda `static/description` hiç yoktu.
- **Nöbetçi test:** `test_the_mapping_covers_every_status` — `field.operation.status`
  seçiminin anahtarları `STATUS_PROGRESS` ve `STATUS_COLOR_INDEX` sözlüklerinin anahtar
  kümeleriyle birebir karşılaştırılıyor. İkisi de bilinmeyen durumda sessizce `0.0` /
  palet 0'a düştüğü için, modele yeni bir durum eklendiğinde çizelge renksiz/boş çubuk
  gösteriyordu; artık test kırmızı oluyor.
- README: kendi test sayısı **11 → 12**, `soft_gantt` tarafındaki sayılar
  **28/139 → 31 python / 169 hoot** (inceleme ölçümü; 169, `soft_gantt` PR #26 sonrası), başlıktaki sürüm satırı
  `19.0.1.1.0` → `19.0.1.1.2`.
- Testler: `-u field_operation_gantt --test-enable --test-tags field_operation_gantt`
  → **12 test, 0 failed**.

## [field_operation: 19.0.2.5.1] — 2026-10-29

### Ekip listesi: işaretli ekip artık üstte

- `field.operation.team` listesinde `priority` kolonu görünüyordu ama liste sıralaması
  önceliğe bakmıyordu: view'da `default_order` yoktu, modelde de `_order` belirtilmemiş
  (Odoo varsayılanı `id`). Canlı kopyada 36 ekip `0`, 2 ekip `1` ve hepsi `sequence = 10`
  olduğu için işaretli ekipler listede oluşturuldukları yerde duruyordu.
- `field_operation_team_view.xml` listesine `default_order="priority desc, sequence, id"`
  eklendi: önce öncelik, sonra elle sıra (`sequence` handle'ı), sonra id — Odoo'nun ürün
  listelerindeki "işaretli olan üstte" davranışının aynısı.
- Not: `list_renderer.js:472-476` gereği handle ancak sıralamanın ilk alanı `sequence`
  iken sürüklenebilir. Öncelik ilk sırada olduğu için sürükleme yine kapalı; `id`
  sıralamasında da kapalı olduğundan davranış kaybı yok. Sürüklemeyle sıralama
  istenirse `default_order="sequence, priority desc, id"` yazılmalı — o varyantta öncelik
  yalnız aynı `sequence` değeri içinde çalışır.
- Testler: `tests/test_team_priority_order.py`, 2 test — arch'taki sıralamayı ve o
  sıralamayla okunan kayıtların işaretli ekibi gerçekten öne aldığını doğruluyor.

## [field_operation_gantt: 19.0.1.1.1] — 2026-10-29

### Gantt açılış penceresi: ay yerine hafta

Planlama ekranı ileriye yazılır; ay penceresi (`default_range="month"`) ayın 29'unda
31 günün 28'ini bitmiş işlerle dolduruyordu. Pencere artık **içinde bulunulan takvim
haftası**: geride bir iki gün bağlam, önünde haftanın kalanı, oklar hafta atlıyor.

- Görünüm arch'ı: `default_range="month"` → `default_range="week"` (`mode="week"` zaten
  hafta ölçeğindeydi; ikisi ayrı nitelik olduğu için pencere ayla açılıyordu).
- `test_the_view_names_the_expected_fields` beklenen niteliği `week` olarak sabitliyor.
- README: pencere bölümü ve nitelik tablosu gerekçesiyle güncellendi.
- Not: pencere daraldığı için ay penceresindeki ~200–400 satırlık okuma ~50–120 satıra iner.

## [field_operation_pest: 19.0.1.1.2] — 2026-10-27

### Pest türü alanı ana iş formunda da servis türüne bağlandı

- PR #21 `pest_type_ids`'i iki forma ekliyordu ama yalnız servis formunu
  (`field.operation.forms`) koşula bağlamıştı; `field.operation` formu
  (`views/field_operation_view.xml`) alanı her servis türünde gösteriyordu.
  Birleşik arch ölçümü: `pest_type_ids | invisible=None`.
- Alan `invisible="service_type_id.type != 'pest'"` ile bağlandı:
  `field.operation` üzerinde `service_type` selection'ı yok, `service_type_id.type`
  ise pest modülüyle `pest` değerini alıyor.
- Testler: pest **5 → 6** — yeni `test_06_pest_type_is_gated_on_the_operation_form`
  birleşik arch'ı `get_view()` ile okuyor; gate geri alınınca kırmızı
  (`{'pest_type_ids': None}` beklenen ifadeye eşit değil).

## [field_operation_disinfect: 19.0.1.1.1 · field_operation_pest: 19.0.1.1.1] — 2026-10-26

### Dezenfeksiyon etiketleri ve haşere alanlarının servis türüne bağlanması

- **`field_operation_disinfect` — i18n:** `before_ph`, `before_cl`, `after_ph`, `after_cl`
  alanları ile `Before Cleaning` / `After Cleaning` grup başlıkları `tr_TR`'de İngilizce
  kalıyordu. Sebep iki katmanlıydı: `tr.po`'da `Before PH` / `Before CL` msgstr'leri boştu,
  `After PH` / `After CL` değerleri ise DB'ye hiç yüklenmemişti (`ir_model_fields.field_description`
  yalnız `en_US` taşıyordu); grup başlıklarının msgid'i potta **hiç yoktu** — pot, view
  `..._disinfection_view` iken üretilmiş, sonra view `..._disinfect_view` olarak yeniden
  adlandırılmıştı. Pot yeniden üretildi (56 → 62 giriş; `Dispenser Type` → `Disinfection Lines`
  yeniden adlandırması, `Email`, `Created By User` ve iki `UserError`/`AccessError` metni de
  pota girdi), `tr.po` pottan mekanik olarak yeniden kuruldu, **58/62** çevrili.
- **Çevrilen metinler:** `Öncesi pH`, `Sonrası pH`, `Öncesi Cl`, `Sonrası Cl`,
  `Temizlik Öncesi`, `Temizlik Sonrası` (+ yeni giren `Dezenfeksiyon Satırları`,
  `Oluşturan Kullanıcı`, `E-posta` ve iki hata mesajı). Kalan 4 boş giriş bilinçli:
  e-posta şablonunun HTML gövdesi (aşağıdaki açık madde), `<span>Form No:</span>`, `ID`,
  `Marc Demo`.
- **`field_operation_pest` — görünürlük:** `pest_type_ids`, `picking_type_id`,
  `source_location_id`, `destination_location_id` ebeveyn formun ana gruplarına koşulsuz
  ekleniyordu (`person_ids` ve `signed` sonrası), bu yüzden depo/dezenfeksiyon formunda da
  çıkıyordu. Dördü de `invisible="service_type != 'pest'"` ile bağlandı; view'ın diğer pest
  blokları (`group name="pest"`, `page name="pesticide"`) zaten servis tipine bağlıydı.
- Testler: pest **4 → 5** (yeni test dört alanın koşulunu view arch'ında doğrular; koşullar geri
  alınınca kırmızı), disinfect **4/4** yeşil. Doğrulama taze scratch DB'de
  (`soft_ds_check`, repo kodundan `-i`): `0 failed, 0 error(s) of 5 tests` / `of 4 tests`.
- DB kanıtı (`soft_ds_check`): dört alanın `field_description->>'tr_TR'` değeri Türkçe,
  `field_operation_forms_disinfect_view` `arch_db->>'tr_TR'` içinde `Temizlik Öncesi` /
  `Temizlik Sonrası` var.
- **Bilinen açık maddeler (bu turda değiştirilmedi):**
  - `field_operation_pest.action_transfer` hiçbir view'da butona bağlı değil; pest irsaliyesi
    UI'dan oluşturulamıyor (`picking_count` bu yüzden her zaman 0). `field_operation_stock` ile
    ilgisi yok — pest `stock`'a bağlı ve picking'i kendi yaratıyor.
  - `field_operation_disinfect/data/email_template.xml:13` gövdesi başka bir şablonun
    ("Purchase Request") kopyası; içerik düzeltilmeli (çevirisi bu yüzden boş bırakıldı).

## [field_operation_report: 19.0.1.1.0 · field_operation: 19.0.2.5.0] — 2026-10-24

### Saha raporlama katmanı ve merge sonrası sayaç tazeleme

- **Yeni modül `field_operation_report`** (salt-okunur): `field.operation` üzerinde
  `report_date`, `person_count`, `duration_per_person`; Saha Hizmet Analizi
  (pivot/graph), Takım Raporu (PDF), Saha Hizmet Dökümü (PDF, Print menüsünde) ve
  Veri Kalitesi listesi + filtreleri.
- **Süre tek kaynaktan:** çekirdek `total_work` kullanılıyor. Modülün ilk taslağındaki
  `duration_hours` alanı kaldırıldı — `close_date` yedeği ve negatif kırpma yüzünden
  aynı hizmet için iki farklı süre üretiyordu (`total_work` ile çelişki).
- **`report_date` şirket saat diliminde** kesilir (`res.company.partner_id.tz`);
  UTC'de kesildiğinde 01:00 İstanbul'da başlayan hizmet bir önceki güne düşüyordu.
  Stored compute olduğu için kullanıcı tz'sine bağlanmaz; bilinmeyen tz'de UTC'ye düşer.
- **Analiz ekranı çoğaltılmadı:** modülün kendi pivot/graph kopyaları yerine çekirdek
  `view_field_operation_pivot` / `view_field_operation_graph` inherit edilip rapor
  alanları eklendi; menü `act_window.view` ile aynı analizi açıyor.
- **Para birimi:** toplamlar şirket para biriminde, kur çevrimi yapılmadan; dönemde
  birden fazla para birimi varsa wizard `multi_currency` bayrağıyla PDF'te uyarı basar.
- **`field_operation` — merge sayacı:** `base_partner_merge._merge` sonrası stored
  `field_operation_count` bayat kalıyordu (sihirbaz FK'leri düz SQL ile taşıyor, ORM
  görmüyor). Merge **öncesi** toplanan tüm atalar (kaynak + hedef taraf) tazeleniyor:
  yalnız `parent_id` yetmiyor (şirket > şube > kontak) ve kaynağın eski ebeveyni
  hizmeti kaybediyor. v19'da `res.partner`'da `parent_path`/`_parent_store` yok,
  `parent_id` zinciri döngü korumasıyla elle yürünüyor. Tazeleme varsayılan context'te
  yapılır: ata yürüyüşü için açılan `active_test=False` context'i sayaca sızarsa
  arşivlenmiş hizmetler de sayılıyor ve akıllı butonla uyuşmuyordu.
- Testler: **9 yeni** (7 raporlama + 2 merge). İzole temiz kurulumda `25 test,
  0 failed, 0 error`, 0 skipped. Düzeltmeler geri alındığında merge ve tz testleri
  kırılıyor (koruma kanıtı); arşiv context'i düzeltmesi geri alındığında yeni merge
  testi `3 != 2` ile düşüyor.
- i18n: `.pot` Odoo `i18n export` ile yeniden üretildi; `tr.po` 71/71 senkron
  (3 bilinen untranslated: iki `print_report_name` ifadesi ve `"on"`).

## [field_operation_geolocation: 19.0.1.6.1] — 2026-10-20

### Erişim hatası: `home_location_id` genel profilde yoktu

- HR yetkisi olmayan bir kullanıcı çalışan kaydını okuduğunda Odoo genel profile
  (`hr.employee.public`) düşüyor; `home_location_id` orada tanımlı olmadığı için
  `Erişim Hatası: "home_location_id" ... çalışanların genel profilleri için
  kullanılamaz` veriyordu (takım formundan çalışan kartı açmak, liste export'u,
  kayıtlı filtre vb.).
- Alan `hr.employee.public` üzerine **stored olmayan related** alan olarak eklendi
  (`models/hr_employee_public.py`): okuma başarılı olur, değer çalışanın kendi
  kaydında kalır, kolon çoğaltılmaz.
- Görünürlük notu: ev adresi artık genel profil üzerinden de okunabilir; KVKK
  başlığındaki "kimler görür" maddesi bu gerçeğe göre değerlendirilmeli.

## [field_operation_geolocation: 19.0.1.6.0] — 2026-10-19

### GPS geçmişi saklama ve chatter gürültüsü

- `team.location.history` için günlük **GPS History Cleanup** cron'u eklendi
  (`ir_cron_cleanup_team_location_history`): `timestamp`'i 60 günden eski kayıtları siler.
  Süre `field_operation_geolocation.location_history_retention_days` sistem parametresiyle
  değiştirilir; geçersiz değerde varsayılan 60 güne döner. Cron aktiftir; ilk çalışmada
  mevcut eski kayıtları da temizler.
- GPS telemetri alanlarındaki (`accuracy`, `device_id`, `status`, `signal_strength`)
  `tracking=True` kaldırıldı; controller artık `tracking_disable=True` ile yazıyor. Böylece
  her ping takım chatter'ına tracking mesajı bırakmıyor.
- **Yükseltme:** `migrations/19.0.1.6.0/post-migration.py` mevcut takımları (arşivliler
  dahil) `company` moduna alır; yeni takımlar `home` başlar. Ev adresi hiç tanımlı değilse
  plan artık uyarı basmaz; uyarı yalnız ev tanımlı ama koordinatsızsa gösterilir.
- Testler: 50 → **53** post-test; `test_location_history_cleanup_drops_rows_older_than_the_window`,
  `test_location_history_cleanup_reads_the_retention_parameter` ve
  `test_a_team_without_a_home_starts_at_the_company_silently` eklendi.
- Yeni alan yok; saklama penceresi sistem parametresinden okunur. 1.5.0'ın yeni alanları
  için migration gerekmez.

## [field_operation_geolocation: 19.0.1.5.0] — 2026-10-19

### Rota evden/firmadan başlar ve aynı noktada biter

- **Kapalı döngü:** `total_km` artık `başlangıç → duraklar → başlangıç` toplamı;
  dönüş bacağı ayrıca `return_km` alanında gösterilir. `leg_km` satırlarının
  toplamı gidiş bacağını verir.
- **Başlangıç noktası seçimi:** `field.operation.team.route_start_mode`
  (`home` / `company`, varsayılan `home`). `home`, takım şefinin
  `hr.employee.home_location_id` adresini kullanır; adres yoksa veya koordinatı
  yoksa firmaya (`base_location_id` → şirket adresi) düşer ve plan ekranı bunu
  uyarı olarak yazar.
- **Yeni alanlar:** `hr.employee.home_location_id` (personel formunda **Ev
  Adresi**), `field.operation.team.home_location_id` (related, takım formunda
  düzenlenebilir), plan sihirbazında `route_start_mode`, `start_location_id`,
  `return_km`.
- **Öneri:** nearest-neighbour + 2-opt artık dönüş bacağını maliyete katar
  (`geo_helpers.suggest_route_order(..., end=)`); aksi hâlde eve en yakın durak
  günün sonuna bırakılabiliyordu.
- **Harita:** çok noktalı sağlayıcılarda rota başlangıç noktasında kapanır;
  yalnız başlangıç+varış destekleyen şablon sağlayıcılarda son müşteri varış
  kalır (X→X üretilmez).
- **Testler:** `uzman_v19_test -u field_operation_geolocation --test-enable
  --test-tags /field_operation_geolocation` → 0 failed, 50 post-test; rota
  planlama dosyası 21 → **27 test**.
- Bu sürümde migration yok; yeni alanlar boş, `route_start_mode` varsayılanı `home`.
  Mevcut takımların `company` moduna alınması 19.0.1.6.0 migration'ında yapılır.

## [field_operation_geolocation: 19.0.1.4.0] — 2026-10-19

### Form ve liste görünümünde alan yerleşimi

- **Form görünümü:** `service_latitude`, `service_longitude` ve `date_localization` alanları
  `create_date` sonrasından `person_ids` bloğunun altına taşındı; konum bilgisi artık ekip/kişi
  bloğunun hemen altında görünüyor. Devralma konumu (`person_ids`) `field.operation` form
  görünümünde mevcut.
- **Liste görünümü:** `is_located` kolonu `optional="show"` → `optional="hide"`. Varsayılan
  olarak gizli, kullanıcı kolon seçicisinden açabilir; `No Coordinates` filtresi ve
  `is_located` üzerine kurulu domain'ler değişmedi.
- **Doğrulama:** `fo_check -u field_operation_geolocation` → hatasız yüklendi (view devralma
  hatası yok). Kod/test değişikliği yok, migration gerekmez.

## [field_operation_gantt: 19.0.1.1.0] — 2026-10-18

### `label` niteliği kaldırıldı: çevrilebilir alan adı riski

- View `label="team_id"` kullanıyordu. Gruplu görünümde satır etiketi zaten `group_by="team_id"`dan
  geliyordu; `label` bu view'da görünür bir etki yapmıyordu.
- Daha önemlisi Odoo `label` niteliğini çevrilebilir metin olarak POT'a alıyor. `tr.po`da bu terim
  çevrilirse arch `label="Ekip"` olur ve `soft_gantt` bir alan adı beklediği için view kırılır.
  `label` kaldırıldı; `team_id` terimi POT/PO'dan çıkarıldı.
- `tr.po`daki eksik çeviriler tamamlandı (Gantt Rengi, İlerleme (%), Plan, iki help metni).
- README'deki tarih/saat ifadesi (UTC saklanır, kullanıcının saat diliminde çizilir), `label`
  satırı ve soft_gantt test sayıları güncellendi.
- **Testler:** 10 → **11** (`test_the_view_has_no_translatable_field_name`); scratch
  `soft_gantt_check`, `-i field_operation_gantt --test-enable --test-tags /field_operation_gantt`
  → 0 failed, 11 test.

## [field_operation: 19.0.2.4.0] — 2026-10-18

### Arşivli takımlar arama panelinden çıkarıldı

- `field.operation.search_panel_select_range`, `team_id` için
  `comodel_domain=[('active', '=', True)]` geçiriyor. Panel, işleri `team_id`'ye göre gruplayıp
  bulduğu her değeri listelediği için arşivli bir takıma bağlı tek bir iş o takımı panelde
  tutabiliyordu; comodel domain'i paneli takımların kendisini okumaya zorlar, tek seçimli
  kategori davranışı korunur (view'da `domain` yalnız `select="multi"` ile kullanılabiliyor).
- Bu kural önce geolocation modülünde yazılmıştı; arama görünümü bu modülde olduğu için
  buraya taşındı.
- **Testler:** 15 → **16** (`tests/test_search_panel.py`: arşivli görünmez, aktif görünür).

## [field_operation_forms_ext: 19.0.1.1.0] — 2026-10-18

### Modül repoya geri geldi: servis formu harita/konum kısayolları (WhatsApp'sız)

- `field.operation.forms` üzerinde **Map** (harita) ve **Geolocate** (konumlandırma) butonları,
  listede **Open Maps**; eylemler `field_operation_geolocation`'ın `geo_helpers`'ını kullanır
  (eski kopyadaki 0.0 koordinat tuzağı ve eşleşme yokken "success" bildirimi gitti).
- `field_operation_whatsapp` bağımlılığı, `action_message_send` ve WhatsApp butonu kaldırıldı
  (modül hazır olunca geri eklenecek).
- `service_latitude` / `service_longitude` (related, stored) + `display_address` compute korunur.
- **Testler:** 5 test (arch'ta Map/Geolocate/Open Maps, harita URL'i, çift sıfır reddi,
  geolocation warning/success, WhatsApp butonunun yokluğu); `fo_check`
  `-i field_operation_forms_ext --test-enable --test-tags /field_operation_forms_ext` →
  0 failed, 5 test.

## [field_operation_contract: 19.0.1.1.0] — 2026-10-18

### Gereksiz arama paneli kaydı kaldırıldı

- `contract_field_operation_filter_view` silindi: `field.operation` arama görünümüne
  `contract_id` alanını ve `<searchpanel>` içine sayaçlı bir `contract_id` kategorisi ekliyordu;
  kullanılmayan bir panel kalabalığıydı. Contract'ın form ve liste görünümleri yerinde.
- **Güncelleme notu:** `-u field_operation_contract` ilk denemede DB'deki eski
  `field_operation_sale_order_form_view` yüzünden `ParseError` verdi (`sale.order.field_operation_id`
  alanı kodda yok). Önce `-u field_operation_sale` çalıştırılınca view yenilendi ve contract
  güncellemesi geçti. Sıra: **önce `field_operation_sale`, sonra `field_operation_contract`**.

## [field_operation_geolocation: 19.0.1.3.0] — 2026-10-18

### Ofis/dispeçer için günlük rota planlama

- **Neden:** modülün asıl kullanıcısı ofiste servis oluşturan planlamacı: müşteri konumları
  üzerinde günün rotasını görmek, işi başlama saatine göre (bugün/yarın) filtrelemek ve
  kayıtları servis ekibine göre görmek istiyor. Öncesinde rota yalnız elle seçilen kayıtlardan
  açılabiliyordu, sıra recordset sırasıydı ve tek konumsuz iş tüm rotayı düşürüyordu.
- **Gün filtreleri (`field.operation` arama görünümü):** *Today (running)* / *Tomorrow (running)*
  `start_date < gün_sonu` ve (`start_date >= gün_başı` veya `end_date >= gün_başı` veya dün
  başlamış açık uçlu iş) kesişimi: dün başlayıp kapatılmamış iş bugünde görünür (canlı veride
  açık işlerin çoğunda `end_date` boş), aylardır kapatılmamış işler plana dolmaz; gün sınırı
  kullanıcı saat diliminde (test: `test_the_day_boundary_uses_the_user_timezone`).
  *No Coordinates* filtresi (`is_located = False`) rotaya giremeyecek işleri önceden gösterir.
- **Rota planı sihirbazı** (`field.operation.route.plan` + `.line`, geçici): takım/gün ön
  seçili gelir (`_default_team_id`: lider → çalışanın takımı → tek takım), duraklar planlanan
  başlama saati sırasıyla listelenir; bacak bacak haversine km (`leg_km` satırın kendi compute
  alanı), nearest-neighbour + 2-opt önerisi, kazanç **≥ %15 ve ≥ 5 km** ise "tutarsız" uyarısı
  (ör. 12:00 Tuzla → Beykoz → Pendik 69,6 km yerine Tuzla → Pendik → Beykoz 39,3 km).
  *Suggest Order*, sürükle-bırak, *Save Order* → `route_sequence`, isteğe bağlı saat kaydırma
  (yalnız plan günü başlayan duraklar), *Durakları Konumlandır* ve *Open Map*.
  Giriş noktaları: iş formundaki **Route Plan** butonu, *Saha Servisi* listesinde
  ⚙ Actions > **Route Plan** ve takım formundaki **Today's / Tomorrow's Route** butonları;
  gün filtresi listede *Today (running)* / *Tomorrow (running)* olarak durur (ayrı menü/
  act_window yok — menüler bu turda kaldırıldı).
- **Liste rota aksiyonu:** `action_show_selected_routes` sırayı `route_sequence`, sonra
  `start_date` ile kurar (`_sorted_for_route`); konumsuz durakları atlar ve bus bildirimiyle
  bildirir; seçim tek takımdansa depodan başlar. Sihirbazın coğrafi kontrolü harici
  servis/anahtar kullanmaz (haversine + nearest-neighbour + 2-opt).
- **Rota başlangıcı:** takıma `base_location_id` (depo) eklendi; boşsa şirket adresi, o da
  konumsuzsa günün ilk müşterisi.
- **Toplu konumlandırma:** *Konumlandır (seçili)* aksiyonu (`action_geolocate_selected`) sonucu
  bulunan/bulunamayan olarak raporlar.
- **Sağlayıcı tarafı:** `route_lat_lon_url` artık gerçekten kullanılıyor (`here`, `other`);
  Mapbox için çok duraklı `rtext` biçimi eklendi; OSM/Google/Bing yerleşik biçimleri korunur.
  Rotanın başlangıcı `lat=0.0` (ekvator) artık düşmüyor — kural `geo_helpers.has_point`.
- **Office User'ın planı boş kalıyordu:** `field_operation`'ın "Office: Own Documents" kuralı
  yalnız kullanıcının kendi + sahipsiz işlerini gösterdiği için, servisleri başka ofis
  kullanıcıları oluşturduğunda plan boş geliyordu. `Office: My Team's Documents` kuralı
  eklendi: ofis kullanıcısı lider/baş/üye olduğu takımların işlerini görür (başka takımı görmez;
  yönetici kuralları zaten tümünü görür).
- **Şema:** `field.operation.route_sequence` (Integer, default 0), `field.operation.is_located`
  (Boolean, stored compute), `field.operation.team.base_location_id` (m2o → res.partner);
  sürüm 19.0.1.2.0 → **19.0.1.3.0**. Migration yok.
- **`field_operation_forms` bağımlılığı kaldırıldı:** servis formu kısayolları artık
  `field_operation_forms_ext` modülünün işi. Bu modülden `models/field_operation_forms.py`,
  `views/field_operation_forms_view.xml`, `tests/test_field_operation_forms_map.py` ve manifest
  bağımlılığı kaldırıldı.
- **Testler:** 33 → **44** (`tests/test_route_planning.py`, 21 test). Doğrulama: `fo_check`
  `-u field_operation_geolocation --test-enable --test-tags /field_operation_geolocation` →
  EXIT=0, **0 failed, 0 error(s) of 44 tests**; ruff/ruff-format temiz.
- **i18n:** pot/po koddan yeniden üretildi; **185 msgid**, tr.po'da boş çeviri yok.
- **Kararlar:** depo = takım `base_location_id` → şirket adresi → ilk müşteri; plan bir
  sihirbaz (geçici model), kalıcı olarak işlere yalnız `route_sequence` (ve istenirse saatler)
  yazılır; rota kontrolü harici servis/anahtar kullanmaz (haversine + 2-opt). Canlıda `-u`
  kullanıcının adımı.

### PR #7 inceleme düzeltmeleri (2026-10-18)

- **Doküman/kod uyumu:** README ve CHANGELOG, "plan bir liste, sihirbaz kaldırıldı" diyordu;
  kod ise sihirbazı gönderiyordu. İkisi de sihirbaz tasarımına göre yeniden yazıldı.
- **`_plan_day_domain`:** `end_date` boş işler gün planından düşüyordu. Açık uçlu iş artık
  **bir önceki günden itibaren** plana giriyor; aylardır kapatılmamış işlerin her günü
  doldurmasını engellemek için pencere bilinçli olarak bir gün (canlı veride açık işlerin
  426/438'inde `end_date` boş). İki test: dün açık → girer, 30 gün önce açık → girmez.
- **`_shift_start_times`:** saat havuzu önceki günün işini de içeriyordu ve saatler günler
  arasında taşınıyordu. Artık yalnız **plan gününde başlayan** durakların saatleri dağıtılır;
  günler arası işin saati korunur. Regresyon testi eklendi.
- **`_notify_missing_stops`:** `missing._notify_missing_stops(missing)` gereksiz parametresi
  kaldırıldı; metot `self` üzerinden çalışır.
- **`leg_km`:** plan compute'u başka modelin alanını yazıyordu; `leg_km` artık satır modelinin
  kendi compute alanı (`@api.depends("plan_id.line_ids.sequence", ...)`), plan compute'u
  yalnız toplamı hesaplar. Bacak km'si için test eklendi.
- **Servis formu kısayolları testleri:** `field_operation_forms_ext`'e 5 test eklendi
  (arch'ta Map/Geolocate/Open Maps, harita URL'i, çift sıfır reddi, geolocation warning/success,
  WhatsApp butonunun yokluğu).
- **Test sayısı:** CHANGELOG'daki 42 → **44** (gerçek koşu; arşivli takım testi
  `field_operation` modülüne taşındı, orada 16 test). `field_operation_forms_ext` 5 test.

## [field_operation_sale: 19.0.1.0.3] — 2026-10-16

### Düzeltme: "Create Sale" butonu satılmış serviste de görünüyordu (mükerrer sipariş üretimi)

- **Buton koşulu eksikti:** `views/field_operation_view.xml` (header butonu) yalnız
  `status not in ('done',)` bakıyordu; `sale_id` dolu servislerde de görünüyordu. Canlı veride
  `status='done'` olan 12879 servisin **11656'sı zaten satışlı** → buton görünür, tıklayan ikinci
  siparişi yaratıp `field.operation.sale_id`'yi yeni siparişe çeviriyordu: eski siparişin o2m'i
  boşalır (sayacı 0'a düşer, stat butonu kaybolur), `sale.order.field_operation_id` eski siparişte
  kalır → iki kayıt karşılıklı farklı şey söyler. Koşul `status not in ('done',) or sale_id` oldu;
  satış tarafındaki `order_types != 'service' or field_operation_id` koşuluyla simetrik.
- **Sunucu tarafı guard eklendi:** wizard'a yalnız butondan girilmiyor, ⚙ Actions bağlamsal
  aksiyonundan da giriliyor (`binding_model_id=field.operation`, orada sadece grup kısıtı var).
  `action_create_sale` artık `sale_id` dolu servis varsa `UserError` ile duruyor ve hiç sipariş
  üretmiyor — `create_sale_service`'teki simetrik guard'ın aynısı.
- **Testler:** 6 → **8** (satışlı serviste UserError + yeni sipariş oluşmaması; buton arch'ının
  `sale_id` koşulunu taşıması).
- **Şema:** yeni kolon `field.operation.sale_line_id` (m2o → sale.order.line, index, `ondelete=set
  null`, `copy=False`); başka alan/veri değişikliği yok. Sürüm 19.0.1.0.1 → 19.0.1.0.2 (canlı `-u`
  sırasında görünür olsun diye).

### Düzeltme: "satış ↔ servis" kenarının kayıtsız kalan yarısı

- **Satır bağı artık yazılıyor:** `create_sale_service` ve wizard, servisin doğduğu satırı
  `sale_line_id`'ye yazıyor (öncesinde `create_sale_service` docstring'i "No line ↔ service link is
  stored" diyordu). Böylece "fatura satırı → core `sale_line_ids` → sipariş satırı → servis" zinciri
  kurulabiliyor; eşleşme servisin doğduğu anda bilinen tek yer olduğu için bu kenar satış tarafının işi.
- **Para birimi/şirket taşınıyor:** servis `with_company(order.company_id)` bağlamında ve
  `currency_id = order.currency_id` ile yaratılıyor (öncesinde EUR siparişin tutarı şirket para
  birimli servise yazılıyordu — probe ile doğrulanmıştı). Wizard yönünde ters durum sessizce
  geçmiyor: sipariş para birimi servisten farklıysa `UserError`.
- **İptal davranışı:** iptal edilmiş siparişte `create_sale_service` `UserError` ile duruyor; var olan
  bağ koparılmıyor (servis yapılmış olabilir: form, imza, stok) — bu bilinçli davranış olarak
  docstring'e yazıldı.
- **Geri doldurma scripti:** `scripts/backfill_sale_line_id.py` (varsayılan **kuru koşu**). İsim veya
  satır tutarı eşleşmesiyle tek adaya düşen servisleri bağlar, çok adaylı/eşleşmeyeni raporlar.
- **Testler:** 8 → **11** (satır bağı + para birimi, iptal guard'ı ve bağın korunması, wizard para
  birimi reddi).

### Ek tur (2026-10-17): wizard para birimi ve fiyat listesi

- **Sipariş para birimi servisten kopamıyor:** wizard `pricelist_id` hiç yazmıyordu; sipariş şirket
  para birimine düşerken `service_price` dönüştürülmeden `price_unit`'e yazılıyordu (EUR servis TRY
  siparişte TRY tutar gibi görünüyordu). `_order_pricelist()` sırayla müşterinin fiyat listesini
  (para birimi uyuyorsa), servis şirketinde aynı para birimindeki listeyi, sonra şirket-nötr listeyi
  seçiyor.
- **Aynı para biriminde liste zorunlu değil:** servis zaten şirket para birimindeyse `pricelist_id`
  boş bırakılır (sipariş yine o para biriminde doğar). Yabancı para biriminde eşleşen liste yoksa
  `UserError` — tutar dönüştürülmediği için yanlış fiyat yazmaktansa durmak doğru.
- **`with_company` recordset karşılaştırma hatası:** `self._order_pricelist(op) in
  env["product.pricelist"]` Odoo 19'da kayıtları env'iyle karşılaştırdığı için her zaman `False`
  dönüyordu (testlerin 3'ü bu yüzden düşüyordu). Kontrol `not pricelist` oldu; liste sorgusu servis
  başına bir kez, döngüden önce yapılıyor.
- **Wizard `active_ids` sahipliği:** `default_get` yalnız `active_model == 'field.operation'` iken
  `active_ids`'i kullanıyor; başka modelden gelen id'ler servis sanılmıyor.
- **Testler:** 11 → **15** (`test_11` yabancı para biriminde liste yoksa ret, `test_12` şirket para
  biriminde listesiz sipariş, `test_13` yabancı para biriminde uygun listeye düşme, `test_14`
  para birimsiz servis, `test_15` yabancı `active_ids`).

### Alan kaldırıldı: `sale.order.field_operation_id` (2026-10-17)

- **Ölçüm (canlı kopya `uzman_fix_check`):** m2o **0 kayıtta** dolu; 12.090 servisin tamamı
  `field.operation.sale_id` üzerinden bağlı, m2o'su dolu olup `sale_id`'si başka siparişi gösteren
  kayıt **0**. Yani kaldırma veri kaybı yaratmıyor; alan pratikte ölüydü.
- **Kaldırıldı:** model alanı, formdaki gizli `<field>`, wizard'ın `sale.order.create` değeri.
  Bağın tek sahibi `field.operation.sale_id` (bir siparişin n servisi olabildiği için m2o zaten
  doğru temsil değildi).
- **Davranış korundu:** "Service" butonu `field_operation_count == 0` iken görünür; akıllı buton tek
  serviste formu, birden fazla serviste listeyi açar; `_prepare_invoice()` ilk servisi faturaya yazar.
- **Testler:** 15 → **16**; `test_04` iki yönlü bağ varsayımı yerine tek bağı (n servis dahil),
  `test_07`, `test_11`, `test_14` "sipariş sayısı değişmedi" kontrolünü kullanıyor, `test_16` akıllı
  butonun tek serviste formu / çok serviste listeyi açtığını sabitliyor.
- **Sürüm:** 19.0.1.0.2 → **19.0.1.0.3**. Odoo 19 `-u` sırasında alan kaydını ve **kolonu** düşürdü
  (`uzman_fix_check`: `ir_model_fields` kaydı yok, `information_schema`'da kolon yok); kolon 0 dolu
  olduğu için veri kaybı yok, geri dönüş gerekirse alan yeniden kurulmalı.

### i18n (2026-10-17)

- **`pot` yeniden üretildi:** `odoo-bin i18n export -l pot` → 19.0 damgası, **47 giriş** (v18
  kalıntısı 33 girişin yerine; sale_line_id yardımı, para birimi/fiyat listesi hataları dahil).
- **`tr.po` sıfırdan kuruldu:** 47/47 çeviri, **0 boş**, yer tutucular birebir (`%s`,
  `%(service_currency)s`, `%(operation)s`); 14 yeni çeviri (9 hata mesajı + `Sale`, `Sales Order
  Line`, `Service Count` ve iki teknik anahtar). `Service Count` yanlış eski kopyası (`Servisler`)
  `Servis Sayısı` olarak düzeltildi.
- **Kopyaya yazıldı:** `odoo-bin i18n import -l tr_TR -w` → alan etiketleri (`Satış`, `Satış
  Siparişi Satırı`, `Servis Sayısı`) ve görünüm terimleri DB'de güncel. Kod çevirisi tr_TR'de
  probe'la doğrulandı: `FO/12686 servisinin para birimi yok: önce bir para birimi ayarlayın.`
  (yer tutucu korunuyor).
- `.mo` üretilmedi (önceki turdaki karar); sunucu `.po`'yu doğrudan yükler.

**Doğrulama (gerçek koşular):** scratch DB `master_sale_check`: `-u field_operation_sale
--test-enable --test-tags /field_operation_sale` → EXIT=0, **0 failed, 0 error(s) of 16 tests**
(hem para birimi turundan sonra hem alan kaldırıldıktan sonra), log'da 0 ERROR/CRITICAL. Canlı veri
kopyası `uzman_fix_check` (`uzman_v19_20261012`'nin pg_dump kopyası; canlı kopyaya yazılmadı):
`-u field_operation_sale` → EXIT=0, `latest_version=19.0.1.0.3`; `sale_line_id` kolonu geldi (0 dolu
— script çalıştırılmadı), `sale_order.field_operation_id` `ir_model_fields` kaydı ve DB kolonu düştü,
`sale.order` formu `or field_operation_count` taşıyor ve eski gizli alanı içermiyor. Gerçek kayıtlarla
probe (hepsi rollback, veriye yazılmadı): sipariş **S08681** (state `sale`, TRY, 1 ürün satırı) →
`create_sale_service` → 1 servis, `sale_line_id` = siparişin satırı, para birimi TRY, tutar 15000.0;
servis **FO/11022** → wizard → **S08694**, servisin `sale_line_id`'si o satır, para birimleri TRY/TRY,
tutar 2500.0 = satır fiyatı; iptal sipariş **S08659** → `UserError: This sale order is cancelled, no
service is created: S08659`. Geri doldurma kuru koşusu (aynı kopya, gerçek veri): scanned=12090,
**matched=7196**, ambiguous=150, unmatched=4744; iki örnek: FO/12683 → S08692'nin satırı (8000.0),
FO/12682 → S08668'in satırı (4500.0). pre-commit 11/11 Passed (ruff 0 ihlal).
Bilinen artıklar: `scripts/backfill_sale_line_id.py` canlıda `APPLY=True` ile çalıştırılacak
(öncesinde `pg_dump -Fc`); canlı `-u` ve `i18n import -w` kullanıcının kendi sunucusunda.

## [field_operation_geolocation: 19.0.1.2.0] — 2026-10-15

### İnceleme turu: "kim online" dürüstleşti, Geolocate butonu, ölü uçlar silindi (rapor: `field_operation_geolocation_inceleme_2026-10-15.md`)

- **P1 — `is_online` iki yönden güvenilmezdi, düzeltildi:** (1) `store=True` olduğu için
  yeniden hesap yalnız `last_update` yazımında tetikleniyordu → ping kesilen takım sonsuza
  dek "Online" kalıyordu (probe: `last_update` DB'den 2 saat geri çekildi, ORM hâlâ True
  okudu); alan artık **store'suz**. (2) `last_update`/`timestamp` `default=now` yüzünden hiç
  ping atmamış yeni takım 5 dk Online görünüyordu; default'lar kaldırıldı. İki regresyon testi
  eklendi.
- **P2 — `action_geolocate_operation` artık formdan erişilir:** operation formunun button_box'ına
  **Geolocate** butonu eklendi (`base.group_user`); eskiden yalnız RPC'den çağrılabiliyordu,
  onchange ise adres değişmedikçe tetiklenmiyordu. Arch testi eklendi.
- **P2 — ölü uçlar silindi:** `/field_team/get_positions` ve `/field_team/get_team_positions/<id>`
  hiçbir çağıranı yoktu (JS yalnız `get_my_team` + `update_gps` kullanır) ve own-team kısıtıyla
  dispeçere de veri vermiyordu; `_serialize_position` ile birlikte kaldırıldı, testi de düştü.
- **P3:** takım tarafındaki 0.0 falsy kontrolü `geo_helpers` kuralına bağlandı ("çift sıfır =
  koordinat yok", `lat=0.0` geçerli) — `action_show_on_map`, `action_show_team_locations` ·
  `mapbox_map.requires_api_key` False (URL'lerde `{API_KEY}` yok; `noupdate=1`, yalnız taze
  kurulumlara iner) · `tr.po`'daki **9 boş çeviri dolduruldu** (Geolocate→Konumlandır,
  Open Maps→Haritada Aç, 2 hata metni; pot=po=130, 0 boş).
- **README:** yasal dayanak satırı, karar için gereken dört teknik gerçeği listeleyen nota
  dönüştü (otomatik başlatma, ~5 dk ping, sınırsız geçmiş, görünürlük sınırı) + KVKK
  dayanağının **kurulumdan önce** belgelenmesi şartı; §6/§9 bayat noktaları düzeltildi.
- **Testler:** 27 → **29** (ölü uç testi düştü, 2 is_online + 1 arch testi eklendi).

**Doğrulama (gerçek koşular):** `-u field_operation_geolocation --test-enable --test-tags
/field_operation_geolocation -d fo_check` → EXIT=0, **0 failed, 0 error(s) of 29 tests**
(ruff-format sonrası iki kez); pre-commit 9/9 Passed; **canlı kopyada `-i` dry-run** →
EXIT=0, 5 sağlayıcı + cron pasif `1 days` + hook 16 kullanıcı, `latest_version=19.0.1.2.0`.
Aynı log'da geolocation ile İLGİSİZ önceden var olan bir satır: `Model muk_mcp.transfer has
no table.` (muk_mcp modülünün tablosu; canlı -i/-u planlanırsa izlenmeli). Sürüm artırılmadı
(şema/migration yok). Canlı sunucuda kurulum/`-u` kullanıcının adımı.

### PR #4 inceleme düzeltmeleri (2026-10-17)

- **README §Güvenlik silinen uçları anlatmayı bıraktı:** paragraf, kaldırılan
  `/field_team/get_positions` ve `/field_team/get_team_positions/<id>` uçlarını hâlâ "`sudo()` ile
  tüm takımları okumaz" diye tarif ediyordu (§9 güncellenmiş, güvenlik paragrafı kalmıştı). Artık
  geriye kalan iki uç (`get_my_team`, `update_gps`) ve iki ucun **kaldırıldığı** yazıyor.
- **Bayat sayılar:** README "35 dosya" → **37** (yeni test dosyası dahil), `static/description/index.html`
  sürümü `19.0.1.1.0` → **19.0.1.2.0** (manifest ile aynı; bir önceki turda `field_operation`
  için düzeltilen aynı hata sınıfı).
- **Koordinat kuralı gerçekten tek yerde:** `geo_helpers`'a değer alan `has_point(latitude,
  longitude)` eklendi, `has_coordinates()` onu çağırıyor. Önceki turun P3 notu "kurala çekildi"
  diyordu ama takım modelinde kural **satır içi kopyaydı** ve testi yoktu; `has_coordinates()`
  servis modelinin `service_*` alanlarına bağlı olduğu için takım modelinde doğrudan
  kullanılamıyordu. `action_show_on_map` ve `action_show_team_locations` artık `has_point` çağırıyor.
- **Testler:** 29 → **33**. `tests/test_team_map_actions.py` (4 test): `lat=0.0` kabul (ekvator),
  çift sıfır `UserError`, çoklu konum aksiyonunun ekvator takımını filtrelememesi, konumsuz takımda
  `UserError`.

**Doğrulama:** `fo_check` `-u field_operation_geolocation --test-enable --test-tags
/field_operation_geolocation` → EXIT=0, **0 failed, 0 error(s) of 33 tests**; mutasyon koşusu
(kural `or` yerine `and`'e çevrildi) → **tam olarak 2 yeni test** hata verdi
(`test_a_lone_zero_latitude_is_still_a_coordinate`, `test_the_multi_location_action_keeps_the_equator_team`),
diğer 31 test geçti; pre-commit 9/9 Passed (2 hook dosya tipi yok diye atlandı). Sürüm artırılmadı
(şema/migration yok).

## [field_operation: 19.0.2.3.0] — 2026-10-15

### İnceleme turu: `contact_mobile` salt-okunur, i18n tazelendi, doküman + temizlik (rapor: `field_operation_inceleme_2026-10-15.md`)

- **P1 — `contact_mobile` write-through kapatıldı (karar a):** alan `related="contact_id.phone",
  store=True, readonly=False` idi (`models/field_operation.py:78`); iş kartında telefon değiştirmek
  kişi kaydının telefonunu **global ve sessizce** yeniden yazıyordu (probe: `op.write(
  {'contact_mobile': '999'})` → partner phone 222 → 999). Liste `multi_edit` ile toplu yazım da
  açıktı. Artık `readonly=True` + açıklayıcı `help`; şema aynı, sürüm artırılmadı.
- **i18n tazelendi:** pot/po koddan 3 string gerideydi (+1 bayat). Koddan yeniden export (iki koşu,
  msgid seti stabil: 350); `tr.po` 344 çeviriyi korudu + 4 yeni çeviri (`Only office users are
  allowed to %s.`, `Signature is too large.`, `rrule_bymonthday` help'i, `contact_mobile` help'i).
  Eskiden beri boş olanlar aynen duruyor: mail template `body_html`, `team_id`.
- **Doküman:** README §8 test sayısı 11 → **14** (`test_service_repeat_wizard.py` belgelendi),
  bayat `(+ derlenmiş tr.mo)` iddiası ve "48 dosya" sayısı düzeltildi, fiyat politikası notu eklendi
  (karar b: portal **bilinçli** gösteriyor — backend Head Office kısıtıyla fark kasıtlı);
  `index.html` sürümü 19.0.2.2.1 → 19.0.2.3.0.
- **Temizlik:** ölü alias `open_team_tasks` kaldırıldı (`models/field_operation_team.py`); sihirbazın
  no-op `raise ve/ue` blokları sadeleşti, genel `except Exception` artık `_logger.exception` ile
  traceback bırakıyor (`wizard/service_repeat_wizard.py`).
- **Bırakılanlar (karar):** durum geçiş guard'ı (c — kural yeterli), 09 bakiyesi priority/`_order`
  (e — açık). 09 raporu m.6 retraksiyonu raporda: `ir_rule` flag'leri default True
  (`base/models/ir_rule.py:27-30`), worker kuralı yazma dahil 4 işleme uygulanır.

**Doğrulama (gerçek koşular):** `-u field_operation --test-enable --test-tags /field_operation
-d fo_check --stop-after-init` → EXIT=0, **0 failed, 0 error(s) of 14 tests**
(`/tmp/fo_check_update.log:75,101-102`); pre-commit 11/11 Passed; i18n export scratch conf'ta
(kullanıcının log'una dokunulmadı); **`uzman_v19_20261012`'ye yazılmadı** — canlıya alım kullanıcının
kendi sunucusunda `-u field_operation` ile (etiket değişmedi, Apps listesi işaret vermez).

**PR #1 gözden geçirme turu (tate1192):** Talep 1 gereği `test_12_contact_mobile_reads_through_
without_writing_back` eklendi — readonly bayrağı, yazımın partner'a akmaması ve read-through sabitlendi
(forms modülündeki muadil desen); suite **15 test**. Ayrıca `tr.po`'nun düşen 3 satırlık Odoo başlığı
geri eklendi (export churn'ü kalmasın). Doğrulama: aynı koşu → **0 failed, 0 error(s) of 15 tests**.
Talep 2 (main/19.0 ayrışması) aynı daldan `main`'e açılan ikinci PR ile karşılanıyor.

## [field_operation_geolocation: 19.0.1.2.0] — 2026-10-13

### Ölü `boolean_button` widget'ı iki görünümden kaldırıldı

`boolean_button` 19.0 web client'ında **kayıtlı değil** ve bilinmeyen widget adı hata vermez:
`getFieldFromRegistry` (`web/static/src/views/fields/field.js:132-142`) `<jsClass>.<widget>` →
`<viewType>.<widget>` → çıplak ad sırasıyla arar, bulamazsa konsola
`Missing widget: X for field of type Y` yazar ve tipin varsayılan widget'ına düşer. Yani alan
görünmeye devam etti, istenen görünüm hiç gelmedi, log'da iz kalmadı.

- `views/field_operation_team_view.xml`: `is_online` computed + readonly (`models/field_operation_team.py:17`)
  → `widget="boolean_toggle" readonly="1"` (core da böyle kullanıyor: `l10n_ec/views/l10n_ec_sri_payment.xml:30`).
- `views/maps_website_view.xml`: `active` gerçek arşiv bayrağı → `widget="boolean_toggle"`.
  `options='{"terminology": ...}'` bu widget'larda 19.0'da yok, kaldırıldı.
- Aynı kalıp `field_operation_whatsapp`'ta zaten düzeltilmişti (testi de var); bu iki yer kalmıştı.
- Test: `tests/test_geolocation_views.py` (2 test, view kayıtlarının arch'ı üzerinden).

**Doğrulama (gerçek koşular):** `-u field_operation_geolocation --test-enable
--test-tags field_operation_geolocation -d soft_gantt_check --stop-after-init` → EXIT=0,
"0 failed, 0 error(s) of 27 tests" (modül istatistiği: 35 test); pre-commit 11/11 Passed.

**Açık (ayrı onay bekliyor):** yeni kurulan takım `is_online = True` görünüyor — `last_update`
alanının `default=fields.Datetime.now` değeri yüzünden (`models/field_operation_team.py:16` +
compute `:66-73`); hiç ping göndermemiş takım 5 dakika "Online". Ayrıntı: legacy inceleme raporu.

## [field_operation: 19.0.2.3.0] — 2026-10-13

### Action context'indeki `partner_display_name_hide_company` kaldırıldı; sürüm etiketi geri alındı

- **Anahtar ölü değil, core okuyor:** `odoo/addons/base/models/res_partner.py:388`
  (`_get_complete_name()`) — truthy iken kişi adı firma ön eki olmadan gösterilir
  ("Hisar Yapı İlkokulu, Cihan Bey" yerine "Cihan Bey"); core da kullanıyor
  (`crm/views/crm_lead_views.xml:450`). **Action** context'inde durduğu için o action'ın
  bütün görünümlerine (list, kanban, form, calendar, graph, pivot) uygulanıyordu → listede ve
  kanbanda partner etiketleri firma adını kaybediyordu. `action_field_operation` context'inden
  çıkarıldı (`views/field_operation_view.xml:338-344`). Alan seviyesindeki kullanımlar korundu
  (formdaki `address_id`/`contact_id`, calendar'daki iki alan, `field_operation_contract` form +
  wizard): orada anahtar sadece o picker'ı etkiler.
- **Sürüm etiketi `19.0.0.1.0` → `19.0.2.3.0`:** etiket 2026-10-09 23:17'de elle düşürülmüştü
  (`field_operation_inceleme_2026-10-09.md:6`) ama DB'lerin `latest_version`'ı 19.0.2.3.0 kaldı;
  etiket aşağı kalınca modül için ileride yazılacak `migrations/<sürüm>/` klasörleri
  kendiliğinden çalışmaz hale geliyordu. Kod değişmedi, yalnız etiket ve README satırı.

**Doğrulama (gerçek koşular):** XML parse OK; `-u field_operation -d soft_gantt_check
--stop-after-init` → **EXIT=0, 0 ERROR**; `ir_act_window` context'inde anahtar yok;
`ir_module_module.latest_version` = **19.0.2.3.0**.

## [field_operation_geolocation: 19.0.1.2.0 / field_operation_whatsapp: 19.0.1.1.0] — 2026-10-12

### Servis formu kısayolları sahibine taşındı; `field_operation_forms_ext` kaldırıldı

`field_operation_forms_ext` (legacy, hiçbir DB'de kurulu değil) `field.operation.forms` için
`action_open_map`, `action_geolocate_address` ve `action_message_send` kopyalarını taşıyordu ve
Whatsapp butonu **grupsuzdu**: formu görebilen ama `field.whatsapp.message` yetkisi olmayan kullanıcı
butonu görüp tıklayınca `AccessError` alıyordu (ölçüldü: `You are not allowed to create 'Send
WhatsApp Message'`). Karar: özellikler sahibi modüle taşınsın, kopya modül **kaldırılsın**.

- **geolocation (19.0.1.2.0):** `field.operation.forms` üzerinde `service_latitude` /
  `service_longitude` (related, stored), `action_open_map`, `action_geolocate_address`; listeye
  **Open Maps** (`base.group_user`), forma **Map** + **Geolocate** (`base.group_user`) butonları.
  Yeni bağımlılık `field_operation_forms`. Ortak mantık tek kaynakta:
  `models/geo_helpers.py` + `maps.website._get_lat_lon_url()` + `res.users._get_map_provider()`.
- **whatsapp (19.0.1.1.0):** aynı **Whatsapp** butonu servis formu görünümüne `groups` ile eklendi;
  aksiyon sihirbazda tek kaynak (`field.whatsapp.message._open_action_for`). Yeni bağımlılık
  `field_operation_forms`.
- **Düzeltilen mantık hataları:** (1) `(0.0, 0.0)` çifti artık "koordinat yok" sayılıyor; eski
  `is None` kontrolü **ölü koddur** (ORM Float'ta NULL'ı `0.0` döndürür, ölçüldü: kolon NULL,
  okuma `0.0`) ve `lat=0.0` (ekvator) geçerli kabul ediliyor; `action_show_selected_routes`'un
  aynı falsy kontrolü de düzeltildi. (2) `action_geolocate_operation` / `action_geolocate_address`
  artık kör "başarılı" demiyor: `geo_localize()` eşleşme bulamazca hata atmaz, bus bildirimi
  gönderir; koordinat oluşmadıysa **warning** dönüyor.
- **Test:** geolocation 15 → **25 test** (yeni `tests/test_field_operation_forms_map.py`, 10 test),
  whatsapp 17 → **23 test** (yeni `tests/test_field_operation_forms_button.py`, 6 test).
- **Forms_ext silindi:** modül dizini legacy'den kaldırıldı; hiçbir gerçek DB'de kurulu olmadığı
  için migration gerekmedi.

**Doğrulama (gerçek koşular):** `-u field_operation_geolocation,field_operation_whatsapp`
`--test-enable` iki DB'de → **0 failed / 0 error (48 test)**; temiz kurulum `fx_check`
(`-i` ile, 51 modül) hatasız; pre-commit/ruff temiz.

**Açık kalan (ayrı iş):** `action_geolocate_operation` `field.operation` görünümlerinde hâlâ
buton olarak yok (RPC'den çağrılabilir); GPS uçlarının hukuki dayanağı `<!-- DOLDURULACAK -->`.

## [field_operation_whatsapp: 19.0.1.0.0] — 2026-10-11

### Repoya alındı + dört P1 düzeltildi (inceleme: `field_operation_whatsapp_inceleme_2026-10-11.md`)

Modül hiçbir DB'de **kurulu değildi** (canlıda `field_whatsapp_log` tablosu bile yok; temiz kurulum
EXIT=0). Gönderim gerçek API değil **deep-link**: tarayıcı WhatsApp penceresini açar, mesajı kullanıcı
gönderir. Karar (a): toparla ve repoya al (deep-link kalıcı kabul edildi). Düzeltilenler:

- **Rapor linki ölüydü (P1):** kod `report_name='field_operation.field_operation_pdf'` arıyordu; öyle bir
  rapor yok (ölçüm: 0 kayıt; gerçek ad `field_operation.field_work_delivery_pdf`, xmlid
  `field_operation.field_operation_action_pdf`). Kutucuk işaretlenince `UserError` atıyordu. Artık xmlid
  ile `env.ref` + gerçek render (ölçüldü: 17 test, gerçek PDF) ve yalnız `field.operation` için.
- **Link müşteride açılmıyordu (P1):** ek `public=False`/token'sız üretiliyordu; `/web/content` anonim
  kullanıcıda `check_access('read')`e düşüp reddediyordu (`ir_binary._find_record`,
  `ir_attachment._can_return_content`). Artık **`access_token`'lı** link üretiliyor (numaralandırma yok),
  görünürlük kararı (b) bu yönde.
- **Şablon arşiv düğmesi kırıktı (P1):** `widget="boolean_button"` v19'da **yok** (registry: boolean,
  boolean_favorite, boolean_icon, boolean_toggle) → `boolean_toggle`'a çevrildi (karar (d)).
- **Günlük kişisel veri + herkese açıktı (P1):** müşteri telefonu ve mesaj metni tüm ofis grubuna
  açıktı, `ir.rule` yoktu. Karar (c): log modeline `company_id` eklendi, **global şirket kuralı**
  (`security/ir_rule.xml`) ve **silme yalnız yöneticide** (ACL 1/1/1/0 + manager satırı).
- **Dürüstlük (P2):** günlük ve chatter artık "WhatsApp opened for …" diyor, günlüğe **temizlenmiş**
  numara yazılıyor (eskiden "gönderildi" deniyor ve ham numara kaydediliyordu) (karar (e)).
- **Yer tutucu doğrulaması:** bilinmeyen `{alan}` kayıtta `ValidationError` (eskiden müşteriye `{yok}`
  olarak gidiyordu).
- **Temizlik:** `boolean_button` dışında buton artık iç içe ikinci `oe_button_box` açmıyor + `groups`
  taşıyor; günlüğe arama görünümü (aksiyonun `search_default_res_model`'i artık çalışıyor); ölü
  `get_sample_templates()`/`get_available_fields_list()` kaldırıldı; `tr.mo` silindi (Odoo `.po`'dan
  üretir); 5 dosyadaki CRLF → LF; ACL ad yazım hataları; manifest `security/ir_rule.xml` + double-quote
  düzeni; `# +++++++ REPLACE` işaretçisi; `except Exception: pass` daraltıldı; suite başlıkları;
  `i18n/*.pot` + `tr.po` (91 msgid, 80 gerçek çeviri korundu); README koda göre baştan yazıldı.

**Not (inceleme sırasında düzeltilen kendi hatam):** CRLF→LF normalizasyonu ikili dosyayı da
(`static/description/icon.png`) dönüştürdü ve PNG bozuldu; ikon **v18 kopyasından byte-byte geri
yüklendi** (md5 `ffbedd8fbb3c03dc672f9e2f577cf9ef`, 256×256, PIL ile doğrulandı).

### Doğrulama
- `-u field_operation_whatsapp --test-enable --test-tags field_operation_whatsapp` → **0 failed / 0 error (17 test)**
- Modül repodan yükleniyor: `field_operation_whatsapp.__file__` → `/home/tate/dev/saha/field_operation_whatsapp/__init__.py`
- pre-commit 11/11 Passed · ruff 0 bulgu · i18n export kullanıcının canlı log'una dokunmadı
- **`uzman_v19_test`'e yazılmadı** (modül orada kurulu değil; kurmak için `-i field_operation_whatsapp`)

**Açık kalan (ayrı iş):** bağımlı modül `field_operation_forms_ext` (legacy, kurulu değil) aynı sihirbazı
kendi `action_message_send` kopyasıyla açar; karar (g) gereği bu turda dokunulmadı.
_(2026-10-12'de yapıldı: modül kaldırıldı, kısayollar geolocation/whatsapp'a taşındı — bkz. en üstteki girdi.)_

## [field_operation_contract_repeat: 19.0.1.0.0] — 2026-10-11

### Repoya alındı + altı P1 düzeltildi (inceleme: `field_operation_contract_repeat_inceleme_2026-10-11.md`)

Modül hiçbir DB'de **kurulu değildi** (temiz kurulum EXIT=0 ile mümkün: sorun bozukluk değil,
sahiplenilmeme) ve canlıda izi yoktu: `uzman_v19_test` → 13.304 `field.operation`, 534 sözleşmeli,
`subject='Scheduled Service'` olan **0**. Karar (a): toparla ve repoya al. Düzeltilenler:

- **`view_mode` yarışı yok — bu modül aksiyonu yeniden yazmıyor**, üretilen kayıtlar
  `field_operation.action_field_operation` ile açılıyor (ölçüm: `view_mode` = `list,kanban,form,calendar,gantt_soft,graph,pivot,activity,leaflet_map`).
- **Saat dilimi (P1):** `_local_to_utc` (kardeş modülden) — `context.tz` → kullanıcı tz → UTC.
  Ölçüm: `tz=Europe/Istanbul` + `2026-11-01` artık `2026-10-31 21:00:00` yazıyor (eskiden `00:00`, ekranda 03:00).
- **Aylık gün varsayılanı (P1):** `rrule_bymonthday` artık `start_date`'ten türüyor (`compute`, `readonly=False`,
  `precompute=True`). Ölçüm: 1 Kasım'da başlayan aylık kural işleri 11'inde üretiyordu, şimdi 1'inde.
- **Sınır sırası (P1):** `islice` ile en fazla `max_operations + 1` tarih üretiliyor; eskiden liste
  tamamen kurulup sonra kontrol ediliyordu (ölçüm: 100.000 tarih 0,139 sn'de üretilip reddediliyordu).
- **Zorunlu alanlar (P1):** `partner_id`/`user_id`/`company_id`/`subject`/`start_date`/`service_type_id`
  `onchange` yerine `compute`+`precompute` ile doluyor; yalnız `contract_id` ile `create` artık
  `NotNullViolation` vermiyor (ölçüm: `null value in column "partner_id"`).
- **Mükerrer koruması (P1):** aynı sözleşmede aynı tarihte kayıt varsa atlanıyor, kaç kaydın atlandığı
  uyarı olarak bildiriliyor ve `params.next` ile üretilen liste açılıyor.
- **İzin (P1):** buton `groups="field_operation.group_field_operation_recurring"` + `invisible="state == 'cancel'"`
  ve ACL satırı da aynı gruba çevrildi (eskiden butonda grup yoktu, ACL ofis grubundaydı).
- **İçerik (P2):** üretilen kayıt `status='draft'` (sözleşme cron üreticisiyle aynı), `end_date = start + 1 gün`
  (Gantt çubuğu görünür), `service_type_id` boşsa sözleşmenin ilk servis tipi devralınıyor.
- **Buton** `context="{'default_contract_id': id}"` ile açık sözleşmeyi taşıyor (P2).
- Temizlik: Türkçe kod yorumları İngilizce'ye çevrildi, `except ValidationError as ve: raise ve` kaldırıldı,
  hata `from error` ile sarılıyor (`noqa: BLE001` gerekçeli), ruff 27 bulgu → **0**, suite başlıkları,
  `i18n/*.pot` + `tr.po` (84 msgid), README baştan yazıldı.

### Doğrulama
- `-u field_operation_contract_repeat --test-enable --test-tags field_operation_contract_repeat` → **0 failed / 0 error (14 test)**
- Modül repodan yükleniyor: `field_operation_contract_repeat.__file__` → `/home/tate/dev/saha/field_operation_contract_repeat/__init__.py`
- pre-commit 11/11 Passed · ruff 0 bulgu · i18n export kullanıcının canlı log'una dokunmadı (boyut+mtime aynı)
- **`uzman_v19_test`'e hiç yazılmadı** (modül orada zaten kurulu değil; kurmak istersen `-i field_operation_contract_repeat`)

## [field_operation: 19.0.0.1.0] — 2026-10-11

### Düzeltildi — tekrar sihirbazında iki kusur (kardeş modülle aynı desen)

`field_operation_contract_repeat` incelemesinde çıkan iki kusur, aynı mantığın kopyası olan bu
modüldeki `service.repeat.wizard`'da da vardı; karar (d+e) uyarınca ikisi de burada da düzeltildi:

- `rrule_bymonthday` artık `dtstart`'ten türeyen bir `compute` (`store=True, readonly=False, precompute=True`);
  eskiden `today.day` idi → 1 Kasım'da başlayan aylık kural işleri ayın 11'inde üretiyordu.
- `max_recurring_operations` sınırı artık `islice` ile tarihler **üretilirken** uygulanıyor; eskiden
  `list(rrule.rrule(...))` tamamen kurulup sonra kontrol ediliyordu (ölçüm: 100.000 tarih 0,139 sn'de).
- Test: `tests/test_service_repeat_wizard.py` (3 test) — ayın günü başlangıçtan, elle değiştirilebilir,
  sınır 5 sn altında ve kayıt üretmeden hata veriyor. Modül suite'i **14 test** (11 → 14).

### Doğrulama
- `-u field_operation --test-enable --test-tags field_operation` → **0 failed / 0 error (14 test)**
- Sürüm **artırılmadı** (istenmedi): bu düzeltmeyi canlıya almak için elle `-u field_operation` gerekir.

## [field_operation_gantt: 19.0.1.0.0] — 2026-10-11

### Repoya alındı + `view_mode` yarışı düzeltildi (inceleme: `field_operation_gantt_inceleme_2026-10-11.md`)

`2026-10-07` raporundaki uyarlama planı uygulanmış bulundu: modül kendi `fo_gantt` view tipini ve gömülü
dhtmlxGantt'ı bırakmış, `soft_gantt` üzerinde `gantt_soft` görünümü kullanıyor, lisans **AGPL-3**, K1/K2
kararları işlenmiş. Bu turda yapılanlar:

- **P1 — `view_mode` yarışı (ölçüldü):** aksiyonun `view_mode` dizesini **üç modül tam dize** olarak
  yazıyordu (`field_operation`, `field_operation_map`, bu modül) → son güncellenen kazanıyordu. Scratch
  DB'de ölçüm: bu modülden sonra `-i field_operation_map` aksiyonu `kanban,list,form,activity,leaflet_map`
  bırakıyordu — Gantt **ve** `calendar`/`graph`/`pivot`/`activity` modları sessizce kayboluyordu.
  Artık veri kaydı yerine **idempotent `<function>`** (`models/ir_actions_act_window.py`): mod okunur,
  `gantt_soft` `calendar`'dan sonra eklenir, kalan modlar korunur. Ölçüm sonrası sıra:
  `list,kanban,form,calendar,gantt_soft,graph,pivot,activity,leaflet_map` — `-u field_operation`,
  `-u field_operation_gantt`, `-u field_operation_map` sonrası **hiçbir mod düşmüyor**.
- Kardeş ayak `field_operation_map` modülünde de düzeltildi (aşağıdaki girdi).
- **Test:** 7 → **10 test** (modun diğer modları düşürmeden eklenmesi, kardeş modül dizeyi ezse bile modun
  geri gelmesi, fonksiyonun idempotent olması).
- **Doküman düzeltmeleri:** README'de `label="partner_id"` yazıyordu (görünümde `label="team_id"`);
  soft_gantt test sayıları bayattı (21 python / 101 JS ölçümüyle güncellendi); `TEKNİK BORÇ` notu
  çözümün açıklamasıyla değişti.
- **i18n:** `i18n/field_operation_gantt.pot` + `i18n/tr.po` üretildi (10 msgid, msgid setleri aynı).
- **Başlıklar:** 6 dosyadaki core başlığı (`# Part of Odoo. See LICENSE...`) suite standardına
  (`# Copyright(C) 2026 - Today Softteknik Bilişim`) çevrildi.
- Sürüm `19.0.1.0.0` kaldı (şema/veri değişikliği yok).

### Doğrulama
- `-u field_operation_gantt --test-enable --test-tags field_operation_gantt` → **EXIT=0, 0 failed / 0 error (10 test)**.
- Scratch DB sıra testi: base → `+gantt` → `+map` → `-u field_operation` sonrası **tüm modlar yerinde**.
- Modül artık repodan yükleniyor: `field_operation_gantt.__file__` → `/home/tate/dev/saha/field_operation_gantt/__init__.py`.
- **`uzman_v19_test`'e dokunulmadı** (modül orada kurulu; repoya taşınma davranışı değiştirmez).

## [field_operation_map: 19.0.1.1.0] — 2026-10-11

### Düzeltildi — aksiyonun `view_mode`'u ezilmiyor, mod **ekleniyor**

`views/field_operation_view.xml` içindeki veri kaydı `view_mode`'u **tam dize** olarak yazıyordu
(`kanban,list,form,activity,leaflet_map`). Bu, aksiyonu paylaşan modüllerde "son güncellenen kazanır"
yarışı yaratıyordu ve iki yönlü hasar veriyordu (scratch DB'de ölçüldü): `-u field_operation_map`,
`field_operation_gantt`'ın `gantt_soft` modunu **ve** core'un `calendar`/`graph`/`pivot`/`activity`
modlarını siliyordu. Artık `models/ir_actions_act_window.py`'deki idempotent fonksiyon data dosyasından
`<function>` ile çağrılıyor: mevcut modlar korunur, `leaflet_map` sona eklenir. Bağlama kaydı
(`ir.actions.act_window.view`, sequence 8) ve `hooks.py` uninstall temizliği değişmedi.

**Davranış notu:** modül artık açılış görünümünü `kanban`'a çekmiyor — eski tam-dize yazımı bunu
dolaylı olarak yapıyordu; şimdi aksiyonun kendi dizesi geçerli (açılış `list`).

**Test:** 4 → **7 test** (modun diğer modları düşürmeden eklenmesi, kardeş modül dizeyi ezse bile modun
geri gelmesi, idempotentlik).

## [field_operation_stock: 19.0.1.0.0] — 2026-10-11

### Düzeltildi (inceleme raporu: `field_operation_stock_inceleme_2026-10-11.md`)

**P0 — modül kuruluyordu ama hiçbir iş yapmıyordu** (sarf onay akışı üç noktadan kırıktı; modül bu
yüzden hiçbir DB'de kurulu değildi ve hatalar hiç yüzeye çıkmamıştı):

1. `stock.move` üzerinde **`name` alanı v19'da yoktur** (v18'de vardı) → picking oluşturma
   `ValueError: Invalid field 'name' on model 'stock.move'` ile düşüyordu (`field_operation_stock_line.py:170`).
2. Ölçü birimi alanı `stock.move`'da **`product_uom`**'dur; `product_uom_id` `stock.move.line` alanıdır →
   birincisi düzeltilmeden görünmeyen ikinci `ValueError` (`…stock_line.py:172`).
3. **`picked` set edilmediği için `stock.move._action_done` hiçbir move'u doğrulamıyordu**
   (`odoo/addons/stock/models/stock_move.py:2282-2286`): transfer `assigned` kalıyor, **stok çıkmıyor**,
   ama sarf satırı `done` işaretleniyor ve iş maliyetine giriyordu (sessiz veri bozulması). Doğrulamadan
   önce `move.picked = True` eklendi.

- **README:** yol/dosya sayısı düzeltildi, "Odoo 19 stok API notları" (§5.1) ve test tablosu eklendi,
  akış adımlarındaki satır referansları güncellendi.
- **Test:** modülde hiç test yoktu → **9 test** eklendi; ilki P0 regresyonu (onaydan sonra move `done` +
  `picked`, picking `done`, kaynak stok **10 → 7**, hedef konumda 3 birim).
- Sürüm artırılmadı: şema/veri değişikliği yok (kod + test).

### Karar sonrası ek düzeltmeler (2026-10-11, aynı sürüm — modül hiçbir DB'de kurulu değil)

İnceleme raporundaki üç karar aynı gün uygulandı (`19.0.1.0.0` kaldı: şema/migration yok, modül henüz
hiçbir müşteri DB'sinde kurulu değil):

- **(c) `confirmed` çıkmazı kapatıldı:** satır formundaki elle **Confirm** butonu kaldırıldı
  (`views/field_operation_stock_line_view.xml`). Bu buton yalnız `state = 'confirmed'` yazıyor, stok
  hareketi üretmiyordu; operation onayı da yalnız `draft` satırları aldığı için o satır bir daha stoğa
  gidemiyor ama maliyete giriyordu. Tek akış artık operation formu → "Sarfı Onayla".
- **(d) `done` satır silinemez:** `unlink` override eklendi (`field_operation_stock_line.py:144-160`);
  doğrulanmış stok hareketinin tek izi o satırdır. Draft satırlar eskisi gibi silinebilir.
- **(e) Çok şirket + ACL:** `security/ir_rule.xml` eklendi (global `company_id in company_ids` kuralı,
  machine modülündeki desenin aynısı) ve manager ACL satırı `base.group_system` →
  `field_operation.service_group_manager`.
- **Test:** 9 → **13 test** (done satır unlink engeli, draft silinebilirliği, satır formunda elle Confirm
  kalmadığı, çok şirket izolasyonu — machine'daki testle aynı desen).
- **Karar beklemeyen/verilmeyen kalemler:** `unit_price`/`subtotal` Float olarak **kalıyor** (karar:
  şema değişikliği yapılmasın). Üçüncü turda uygulananlar: boş ikon (1×1 px) yerine **suite ikonu**
  (256×256, md5 `8a1c447c…`) · **i18n iskeleti** (`i18n/field_operation_stock.pot` + `i18n/tr.po`,
  76 msgid; metinler karar gereği değiştirilmedi, `tr.po` boş msgstr'lerle duruyor) · maliyet alanlarının
  pozisyonel `//group/group[2]/field[@name='total_work']` çapası **`//field[@name='total_work']`** oldu
  (isim tabanlı; form arch'ında tek geçiyor — inherit edilmiş arch'ta üç alan doğrudan `total_work`
  sonrasında görünüyor, kontrol edildi) · `action_confirm` metodu **kaldı** ama artık RPC/entegrasyon
  için olduğunu anlatan docstring taşıyor.

### Doğrulama
- Kurulum (`soft_gantt_check`): `-i field_operation_stock --stop-after-init` → **EXIT=0**, ERROR/CRITICAL/
  `ParseError` yok, `state=installed`.
- Testler (`-u field_operation_stock --test-enable --test-tags field_operation_stock`) →
  **0 failed, 0 error(s) of 13 tests**; aynı sonuç temiz kurulumda (uninstall → `-i`) da alındı.
- DB kontrolü: kural `[('company_id', 'in', company_ids)]` + `global=True` olarak yazıldı; ACL satırları
  `Saha Çalışanı` / `Ofis Kullanıcısı` / `Admin` (yani `service_group_*`) gruplarına bağlı.
- Modül `apps/saha_legacy`'den repo köküne taşındı; canlı yükleme yolu doğrulandı
  (`field_operation_stock.__file__` → `/home/tate/dev/saha/field_operation_stock/__init__.py`).
- **`uzman_v19_test`'e dokunulmadı** (modül orada kurulu değil).

## [field_operation_worker: 19.0.1.1.0] — 2026-10-10

### Düzeltildi (inceleme raporu: `field_operation_worker_inceleme_2026-10-10.md`)

**P0 — modül hiç kurulamıyordu** (`-i` → EXIT=255, `CRITICAL Failed to initialize database`).
Gerçek engel: form görünümü **var olmayan bir metodu** çağırıyordu — `<button name="action_send_mail">`,
oysa `field.operation` üzerindeki metot **`action_send_report_mail`** (`field_operation.py:390`); Odoo 19
`type="object"` butonların modele çözülmesini doğruluyor → görünüm doğrulaması kurulumu düşürüyordu.

> **Düzeltme (dürüstlük notu):** inceleme ilk turda kök nedeni aynı header'daki **yorumlanmış butonlar**
> olarak gösterdi (hata mesajının “near:” bağlamı yorum bloğunu basıyordu). Kontrollü A/B denemesi bunu
> çürüttü: base modül de yorum içeren görünümlerle sorunsuz kuruluyor; yorumlar varken metot düzeltilince
> kurulum **EXIT=0**. Yani asıl engel metottu. Yorumlanmış ölü kod yine de kaldırıldı (kural ihlali) ve
> **her iki nedeni de koruyan** bir regresyon testi eklendi.

- **Ölü kod:** form header'ındaki 6 satır yorumlanmış ölü buton (`action_planned`/`action_cancel`/`action_draft`)
  silindi (karar: butonlar geri getirilmedi, mevcut akış korundu).
- **Görünüm adları worker'a özgü yapıldı:** `field.operation.{select,list,form,kanban}.worker` (önce base
  modülle birebir aynıydı → Görünümler listesinde ayırt edilemiyordu).
- **Manifest:** sürüm `19.0.1.1.0`; gömülü `description` (var olmayan **calendar** görünümünü iddia ediyordu),
  `contributors` ve boş `demo`/`assets`/`external_dependencies` anahtarları kaldırıldı.
- **README:** yol düzeltildi, calendar iddiası kaldırıldı, dosya sayısı güncellendi, **kurulum notu (P0)**
  ve test durumu eklendi; `static/description/index.html`'deki eski sürüm numarası düzeltildi.
- **Test:** modülde hiç test yoktu → **6 test** eklendi (kurulum regresyonu: yorumsuz arch + çözülemeyen
  object buton yok; worker'a özgü görünüm adları; aksiyon + `act_window.view` bağlantıları; worker menüsü ve
  grubu; **worker kayıt kuralı görünürlüğü** (atanmış iş görünür, atanmamış görünmez); `my_jobs` filtresi).

### Doğrulama
- Temiz kurulum (`work_verify2`): `-i field_operation_worker --test-tags /field_operation_worker` →
  **EXIT=0, 6/6 test YEŞİL**; sürüm `19.0.1.1.0`; DB'de görünüm adları `field.operation.*.worker` ✔;
  yorum düğümü **0**; ruff 0; CRLF 0; pre-commit 10/10.
- **`uzman_v19_test`'e dokunulmadı** — modül orada kurulu değil (kurulamıyordu).

## [field_operation_map: 19.0.1.1.0] — 2026-10-10

### Düzeltildi (inceleme raporu: `field_operation_map_inceleme_2026-10-10.md`)

İnce bir harita yapıştırıcı modülü (`field.operation` için `leaflet_map` görünümü + `display_address` alanı).
Kurulum engeli yoktu (`soft_web_map` bağımlılığı çözülüyor).

- **`uninstall_hook` aşırı genişti:** `view_mode`'unda `leaflet_map` geçen **tüm** aksiyonları tarayıp "yalnız harita"
  olanları **siliyordu** → yöneticinin oluşturduğu ilgisiz bir aksiyon da silinebilirdi. Artık **yalnız bu modülün
  değiştirdiği aksiyonu** hedefliyor: `leaflet_map` modunu çıkarıyor, diğer modların sırasını koruyor, **hiçbir şey
  silmiyor** ve idempotent.
- **i18n tamamen ölüydü:** `.pot`/`tr.po` 109 msgid taşıyordu ama koddaki `_()` metni **0** (çok daha büyük bir eski
  sürümden kalma). Koddan **yeniden üretildi**: 4 gerçek girdi (`Display Address`, `Display Name`, `Field Operation`, `ID`),
  pot ve tr.po kümeleri birebir aynı, boş çeviri yok.
- **Ölü dosyalar silindi:** manifestte geçmeyen **0 baytlık** `data/ir_actions_server.xml`; hiçbir yerde referansı
  olmayan `static/src/img/marker-icon*.png`; içeriği README değil **OpenStreetMap karo sunucu notları** olan `README.rst`.
- **Manifest:** sürüm `19.0.1.1.0`; gömülü `description`, boş `demo`/`assets`/`external_dependencies` ve standart dışı
  `contributors` kaldırıldı; **`soft_web_map` dış bağımlılığı** (harita görünüm tipini sağlıyor; bu repoda değil,
  `apps/soft` altında) İngilizce yorumla ve README'de belgelendi.
- **Standart:** ruff **3 → 0** (I001, F401, E501), CRLF → LF, README yolu (`apps/saha/...`) ve iddiaları düzeltildi,
  `static/description/index.html`'deki yanlış "kendi JS katmanı var" iddiası kaldırıldı.

### Doğrulama
- Temiz kurulum (`map_verify2`): `-i field_operation_map --test-tags /field_operation_map` → **4/4 test YEŞİL**, EXIT=0;
  sürüm `19.0.1.1.0`; ruff 0; CRLF 0; XML'ler parse edildi; i18n pot=tr.po=4 (fark 0, boş 0); pre-commit 10/10.
  Testler: `display_address`, harita görünümü + aksiyon bağlantısı ve **ilgisiz bir harita aksiyonunun hook'tan
  sonra hâlâ durduğu** regresyon testi.
- **`uzman_v19_test`'e dokunulmadı** — modül orada kurulu değil.

## [field_operation_geolocation: 19.0.1.1.0] — 2026-10-10

### Düzeltildi (inceleme raporu: `field_operation_geolocation_inceleme_2026-10-10.md`)

P0 yoktu (kurulum EXIT=0, `post_init_hook` idempotent); **9 P1** kapatıldı:

- **Konum sızıntısı (gizlilik):** `get_positions` / `get_team_position` `.sudo()` ile **tüm takımları** döndürüyordu →
  her iç kullanıcı tüm takımların canlı konum/batarya/şef bilgisini görebiliyordu. Artık **yalnız kullanıcının kendi
  takımı** (yazma tarafı zaten sınırlıydı). Gerekçe kodda: konum = kişisel veri, en az yetki.
- **API anahtarı ifşası:** `maps.website` ofis grubunda **tam yetkiliydi** ve `api_key` düz metin `Char`'dı →
  artık ofis grubu **salt-okunur**, yazma/silme **manager**'da, `api_key` **`password=True`** (maskeli).
- **GPS geçmişi gizliliği:** `team.location.history` üzerinde **kayıt kuralı yoktu** (herkes her takımın izini
  okuyup silebiliyordu) → kullanıcı **kendi takımının** kayıtlarıyla sınırlandı, manager tam yetkili.
- **Cron:** "Daily" adıyla **saatlik ve AKTİF** kuruluyordu; "denendi" işareti olmadığı için koordinatı bulunamayan
  **aynı ilk 50 kayıt sonsuza dek** yeniden deneniyor, `time.sleep(1.1)` ile worker ~55 sn bloke ediliyordu →
  artık **kapalı kuruluyor** (`active=False`), **günlük** (`1 days`), her denemede `geo_localize_attempted` işareti
  yazılıyor ve başarısız kayıt **30 gün** sonra yeniden deneniyor; `noupdate` kaldırıldı (tanım yükseltmede uygulanır).
- **JS "başlat" sessizce başarısız oluyordu:** `status:'started'` Selection'da yok → yazım patlıyor, **hiçbir şey
  kaydedilmiyordu**, buna rağmen "GPS Takibi Başlatıldı" gösteriliyordu → geçerli status gönderiliyor, sunucu hatası
  kullanıcıya bildiriliyor, `onWillUnmount` ile temizlik, `_t` çevirileri, `device_id` artık `userAgent` değil
  (randevu jetonu); geçersiz status yüzünden **konum yazımı düşmüyor** (yalnız geçersiz alan atılıyor).
- **Girdi doğrulama:** enlem/boylam aralığı, `float()` dönüşümü, `battery_level` 0-100, `status`/`signal_strength`
  beyaz listesi, `timestamp` doğrulaması; **`0.0` koordinatı artık meşru** (truthiness tuzağı kapandı).
- **i18n tümüyle bayattı** (var olmayan alan/dosya/aksiyon, mevcut 24 metnin 21'i eksik) → koddan **yeniden üretildi**:
  `.pot` ve `tr.po` **127 msgid**, kümeler birebir aynı, çevirisiz girdi yok.
- **Windows NTFS artığı** (`tests/__init__.py<U+F02A>Zone.Identifier`) silindi; `data/maps_website_data.xml`
  URL'lerindeki kaçmış satır sonu/girintiler temizlendi + dosya `noupdate="1"`; mapbox `provider_type` düzeltildi.
- **P2:** N+1 (`search_count` döngüde → `_read_group`), rota geçmişi **en yeni** noktalar (`order desc`), geçmiş
  modeline indeks + `_order`, `res_users.create()` gereksiz override'ı kaldırıldı, `active=True` filtresi, geniş
  `except`/B904, Türkçe kod+loglar İngilizceye, `logout`/emoji loglar temizlendi, `widget="selection"` (legacy)
  kaldırıldı, README yolu/iddiaları düzeltildi, manifest `19.0.1.1.0` + `hr`/`base_geolocalize` beyanı, ruff **~63 → 0**, CRLF 0.

### Doğrulama
- Temiz kurulum (`geo_verify2`): `-i field_operation_geolocation --test-tags /field_operation_geolocation` →
  **15/15 test YEŞİL**, EXIT=0; cron **`active=false`, `1 days`** ✔; `maps.website` 5 kayıt; `api_key` alanı maskeli ✔;
  9 XML parse edildi; i18n pot=tr.po=127 (fark 0); pre-commit 10/10.
- **`uzman_v19_test`'e dokunulmadı** — modül orada kurulu değil.

## [field_operation_attendance: 19.0.1.1.0] — 2026-10-10

### Düzeltildi (inceleme raporu: `field_operation_attendance_inceleme_2026-10-10.md`)

**Modül bozuktu:** kendi 25 testinin **8'i kırmızıydı** (ölçüldü), ikisi gerçek muhasebe hatası:

- **P0 (ay sınırı):** ayı aşan işler **tamamen düşüyordu** — sorgu yalnız `start_date`'e bakıyordu. Artık gerçek
  kesişim kuralı (`start ∈ dönem` VEYA `end ∈ dönem` VEYA dönemi kapsayan iş).
- **P0 (gün kırpma):** gün **numarası** ay kontrolü olmadan kullanılıyordu → Şubat 28 işi Mart raporunda 28. günü
  sayıyordu ve ayı aşan aralıkta kalan günler atılıyordu. Artık **tarih kesişimi**: her ay kendi payını sayıyor
  (Şubat 27 → Mart 2 işi 52 saat yerine **26 saat**).
- **P1 (saat):** çok günlük işin tüm duvar saati süresi başlangıç ayına yazılıyordu → artık günlerde olduğu gibi
  dönem sınırına **kırpılıyor** (gün ve saat tutarlı).
- **P1 (yetki/tutarlılık):** rapor `field.operation`'ı çağıranın kayıt kuralıyla okuyordu → **aynı ay iki kullanıcıda
  farklı toplam** çıkıyordu; ayrıca şirket filtresi yoktu. Artık `sudo()` + açık `company_id` filtresi.
- **P1:** hafta sonu sayılmaya devam ediyor ama **işaretli ve ayrı toplanıyor** (`work_days` / `weekend_days` /
  `total_days`); "seçim yapılmadı = tüm aktif personel" davranışı belgelendi ve şirketle sınırlandı; dönem sınırları
  **kullanıcı saat diliminden** üretiliyor; `raise ... from e`; xlsxwriter hatası artık sessizce yutulmuyor;
  `ir.attachment` tekrar üretilmiyor (dedupe + `res_model/res_id` bağlama); `date.today()` → `context_today`.
- **P1 (rapor):** aksiyon `field.operation`'a binding'li, wizard ACL'i yalnız ofis grubunda olduğu için **Field Worker
  tıklayınca AccessError** alıyordu → aksiyona `group_ids` eklendi (menü ile ACL hizalandı).
- **P2:** ölü `team_name`/`day_details`/`days_in_month` kaldırıldı; PDF adı ay adını basıyor (`..._March_2026.pdf`);
  TransientModel'e rapor binding'i kaldırıldı; `paperformat default` (v19'da okunmuyor) kaldırıldı; manifest
  `external_dependencies={'python':['xlsxwriter']}` + `depends += hr`; i18n yeniden üretildi (59 girdi, header 19.0,
  ölü girdi silindi, PO biçim ihlali düzeltildi); README yolu/sayıları düzeltildi ve eksikler dürüstçe yazıldı.

### Doğrulama
- **Yeni scratch DB (`att_verify`): `-i field_operation_attendance --test-tags /field_operation_attendance` →
  33/33 test YEŞİL**, 0 failed/error (bağımsız koşu); ruff **~44 → 0**; CRLF 0; tüm XML'ler parse edildi; pre-commit temiz.
- **`soft_gantt_check` notu:** o DB'de test registry'si bozuk (`res_company.security_lead` NOT NULL; kolon DB'de var,
  normal kurulumda sorun yok) → testler orada ortamsal hata veriyor; temiz DB'de yeşil.
- **`uzman_v19_test`'e dokunulmadı** — modül orada kurulu değil.

## [field_operation_agreement: 19.0.1.1.0] — 2026-10-10

### Eklendi
- Modül repoya alındı (inceleme + Faz 1+2).
- `tests/test_field_operation_agreement.py` — **8 test** (modülde test yoktu).
- `is_expired` (computed) + `_cron_expire_agreements()` + `data/ir_cron_data.xml` (**kapalı** kurulur: `active=False`).
- İmza damgalama (`write()`) + imza bütünlüğü constraint'i; PDF'te imza görseli, tarih ve referans.

### Düzeltildi (inceleme raporu: `field_operation_agreement_inceleme_2026-10-10.md`)
- **P1 — şablon değişkenleri bozuluyordu:** `self.variable_ids = (5, 0, 0)` **çıplak tuple**; ORM bunu CLEAR komutu
  saymayıp elemanları id olarak yorumluyordu (liste temizlenmiyor, yanlış kayıt bağlanıyordu). `[fields.Command.clear()]`
  oldu. (Not: `fields.Command.clear()` tek başına yazılsaydı aynı hata geri gelirdi — dönen 3-tuple.)
- **P1 — constraint içinde yazma:** `_check_expired` bir `@api.constrains` içinde `status='expired'` yazıyordu ve
  docstring yanıltıcıydı. Yazma kaldırıldı; süre bitimi **günlük cron** + `is_expired` computed ile yönetiliyor.
- **P1 — yetki/durum guard'ları:** durum metotlarında sunucu tarafı grup kontrolü (yalnız ofis grubu) ve kaynak-durum
  kontrolü eklendi; view butonları da `groups=` ile sınırlandı (Field Worker salt-okunur olduğu için AccessError alıyordu).
- **P1 — imza bütünlüğü:** imza yazılınca `signed`/`signed_on`/`signed_by` damgalanıyor; `signed=True` ise imza ve
  imzalayan zorunlu. PDF artık imza görselini (bozuk `'%s' % bytes` yerine `image_data_uri`), tarih ve referansı basıyor.
- **P1 — silme:** `service_group_user`'ın unlink hakkı kaldırıldı (silme yalnız manager) + `unlink()` guard'ı:
  bağlı operasyonu olan sözleşme silinemez (öncesinde operasyonlar sessizce bağsız kalıyordu).
- **P1 — gerçek müşteri verisi:** örnek şablonda gerçek müşteri (ad, adres, telefon, VKN, e-posta) vardı ve her
  kurulumda yükleniyordu → **anonimleştirildi** ve `demo/` altına taşınıp manifest `demo` listesine alındı
  (üretim kurulumuna artık hiç girmiyor). Aynı içerikli yetim `data/demo_agreement_template.xml` silindi.
- **P2:** `reference` unique + sequence yoksa hata; `contact_id` partner doğrulaması; `currency_id` şirketle ilişkili;
  `template_id` domain'ine şirket/aktif filtresi; `check_company` etkin (`_check_company_auto`); şablon `content`
  sanitize açık; `_get_field_value` allowlist + dar `except` + doğru tarih/liste biçimi; `sample_value` help'i
  gerçek davranışa uyduruldu; `variable.sequence` + `unique(template_id, name)`; `Date.context_today`; menü sequence
  çakışması; boş `context` alanı; `pdf_menu.xml` → `agreement_report.xml`; `action_load_template` dolu içeriği ezmiyor.

### Doğrulama
- `soft_gantt_check`: `-u field_operation_agreement --test-tags /field_operation_agreement` → **8/8 test yeşil**,
  0 failed/error (bağımsız koşuyla doğrulandı); kurulum **EXIT=0**; tüm XML'ler parse edildi; **ruff 5 → 0**; CRLF 0.
- **`uzman_v19_test`'e dokunulmadı** — modül orada **kurulu değil**; kurulum ayrı onay bekliyor.

## [field_operation_contractor: 19.0.1.1.0] — 2026-10-10

### Eklendi
- Modül repoya alındı (inceleme + Faz 1+2).
- `tests/test_field_operation_contractor.py` — **16 test** (modülde hiç test yoktu).
- Partner formunda taşeron işleri için **smart buton** (`service_contractor_count` + listeye geçiş).
- `res.partner.contractor_job_ids` (ters o2m) — sayacın doğru tetiklenmesi için.

### Düzeltildi (inceleme raporu: `field_operation_contractor_inceleme_2026-10-10.md`)
- **N+1 sorgu:** `res.partner` sayacı döngü içinde `search_count` çağırıyordu → her partner için ayrı SQL.
  Artık tek `_read_group` + `@api.depends('contractor_job_ids')` (partner listesi binlerce kayıtta da tek sorgu).
- **`display_name`:** yalnız taşeron adını döndürüyordu → m2o'da hangi **iş** olduğu görünmüyordu; artık
  `"<taşeron> - <iş>"`, tek değer varsa o. Döngü değişkeni `camp` → `job`.
- **`is_contractor` senkronu:** davranış aynı, ama yalnız gerçekten değişen partnerler yazılıyor ve yazım
  gerekçeli `sudo()` ile (sistem bayrağı; `res.partner` yazma hakkı olmayan kullanıcı akışı kırmıyor).
  Kalan-iş kontrolü tek sorguya indi; `active_test=False` ile arşivli iş de "iş var" sayılıyor (gerekçesi kodda).
- **ACL:** taşeron işini silme hakkı `service_group_user`'dan alındı (silme yalnız manager) — sözleşme modülündeki
  kararla tutarlı.
- **Manifest:** sürüm `19.0.1.1.0`; gömülü `description`, boş `demo`/`assets`/`external_dependencies` ve
  standart dışı `contributors` kaldırıldı.
- **Standart:** ruff **2 → 0**, CRLF 0, kod/docstring İngilizce; XML'lerde `attrs` yok.

### Doğrulama
- `soft_gantt_check`: `-u field_operation_contractor --test-tags /field_operation_contractor` →
  **16/16 test yeşil**, 0 failed/error (bağımsız koşuyla doğrulandı); tüm XML'ler parse edildi; ruff 0.
- Canlı ölçüm: `uzman_v19_test`'te yalnız **2 iş kaydı** ve 1 bağlı operasyon var (modül pratikte kullanılmıyor);
  düzeltmeler bu iki kaydı etkilemiyor.

## [field_operation_contract: 19.0.1.1.0] — 2026-10-10

### Eklendi
- Modül repoya alındı (derin inceleme + düzeltmelerle).
- `tests/test_contract_review_fixes.py` — 16 spec testi (mevcut 50 testin üzerine).
- Sunucu tarafı grup guard'ları (`_check_service_group_user` / `_check_service_group_manager`); `action_recurring_process` yalnız manager.
- `unlink()` override (bağlı sipariş/operasyon varsa silmeyi reddeder).

### Düzeltildi (inceleme raporu: `field_operation_contract_inceleme_2026-10-10.md`)
- **P0 (canlıda patlamıştı):** header modunda tekrar, dönem sonu yerine **bugünü** `last_date_processed` yazıp
  `recurring_next_date`'i bir gün ileri kuruyordu → aylık sözleşme **her gün** sipariş + operasyon üretiyordu.
  Kanıt: 65 sözleşmeden **613 sipariş**; 2026-03-04..09 arası **günde 33-38 sipariş**; ardından cron kapatılmış
  (`ir_cron` pasif, son çalışma 2026-03-09). Header yolu artık satır yolundaki `_get_period_end_date()` mantığını
  kullanıyor; `recurring_next_date` elle yazılmıyor (computed alan eziliyordu).
- **Portal PDF ucu 500 veriyordu:** `_render_qweb_pdf([id])` — v19 imzası `(report_ref, res_ids, data)`; artık
  rapor referansı ile çağrılıyor ve portaldan yapıldığı için `sudo()` kullanılıyor.
- **Yetki:** durum metotları ve sihirbaz sunucu tarafında grup kontrolü yapıyor (view'daki `groups=` yeterli değildi).
- **Silme/iptal:** sözleşme silinince siparişleri sessizce öksüz bırakıyordu → artık reddediliyor; `action_cancel`
  bağlı taslak sipariş/operasyonları iptal ediyor. `sale.order.service_contract_id` `ondelete='restrict'`.
- **Sihirbaz guard'ları:** aynı sipariş iki kez dönüştürülemez; iptal/tamamlanmış sipariş reddedilir; `order_types`
  sunucuda doğrulanır; partner siparişten türetilir; tek tip periyot (ör. haftalık) artık sözleşmeye yazılıyor;
  boş satır/servis tipi kontrolü. Sipariş state'i koşulsuz `sent`'e çekilmiyor.
- **Tekrar motoru:** `recurring_interval >= 1` kısıtı (0/negatif değer `_get_period_end_date` döngüsünü sonsuza
  sokuyordu); döngüye ilerleme güvenliği; `@api.depends` listesine `remaining_count` eklendi; çok-şirkette
  `create` çağrıları doğru şirket env'i ile yapılıyor; döngüdeki `message_post` sözleşme başına tek özet mesaja indi.
- **İmza bütünlüğü:** `signature_status` True ise dosya/isim/tarih zorunlu (`ValidationError`).
- **Ölü kod:** `to_renew` state'i ve kullanılmayan `unit_price` alanı kaldırıldı; wizard'daki kullanılmayan alanlar,
  kullanılmayan importlar, yorumlu `numbercall`/`doall` temizlendi.

### Standart
- Kod/docstring/help tamamı İngilizce; `t-esc` → `t-out` (~30); portal imza görseli `image_data_uri` ile düzeltildi;
  PDF'te alıcı imzası basılıyor + sabit Türkçe metinler İngilizce; aynı tablodaki iki "Total" ayrıldı; cron
  `forcecreate="1"` + açık `nextcall`; ruff **127 → 0**, CRLF → LF.

### Doğrulama
- `soft_gantt_check`: `-u field_operation_contract --test-tags /field_operation_contract` →
  **67/67 test yeşil** (50 mevcut + 16 yeni + 1), 0 failed/error; tüm XML'ler parse edildi; ruff 0.

## [field_operation_disinfect: 19.0.1.1.0] — 2026-10-10

### Eklendi
- Modül repoya alındı (inceleme + düzeltmelerle).
- `tests/test_field_operation_disinfect.py` — 4 test.
- `action_send_disinfect_mail()` + forma "Email" butonu (şablonun artık çağıranı var).

### Düzeltildi (inceleme raporu: `field_operation_disinfect_inceleme_2026-10-10.md`)
- **Kayıt kuralı:** `disinfect_user_rule` yalnız takım liderini kapsıyordu ve
  `('forms_id.team_leader_id','=',False)` dalı **sahipsiz satırları bütün saha kullanıcılarına açıyordu**
  (canlıda 23 satır). Kural forms modülüyle hizalandı: `forms_id.team_leader_id = user.id` **veya**
  `forms_id.person_ids.user_id = user.id`; orphan satırlar yalnız manager'da kalıyor.
- **PH/CL ikiliği:** ölçüm — form tarafı (Char) 813/812/813 dolu, satır tarafı (Integer) **0/0/0**;
  satır seviyesindeki ölü alanlar kaldırıldı, gerçek değerler formda kalıyor.
- **Ölü `code` alanı** (0/1.326) kaldırıldı; referansı `DIS-` serili `name` tutuyor.
- **E-posta şablonu:** adı "Field Biocide" ve konusu Türkçe "EK-1 Biyosidal Uygulama Formu" idi, koda
  referansı yoktu → "Disinfection Service Form" olarak yeniden adlandırıldı ve bir aksiyona bağlandı.
- **Etiketler:** satır koleksiyonu "Dispenser Type" → "Disinfection Lines"; ACL `name` kolonu
  kopyala-yapıştır "field_biocidal" idi → "Disinfection Lines/Products".
- **Standart:** sürüm `19.0.1.1.0`; CRLF → LF, sonda satır sonları, ruff 16+ → 0 + `ruff format`;
  yorumlu ölü kod (model + res_company + ürün view) temizlendi; `field.disinfect.product` sıralaması eklendi.

### Doğrulama
- `soft_gantt_check`: `-u field_operation_disinfect --test-tags /field_operation_disinfect` →
  **4/4 test yeşil**, 0 failed/error; tüm XML'ler parse edildi, ruff 0, CRLF 0.
- Canlı ölçüm (uygulanmadan önce): 1.326 satır / 1.191 form; kural düzeltmesi atanmış personeli kapsar,
  23 orphan satır sahadan çekilir; PH/CL alan silmeleri 0 dolu olduğu için veri kaybı yok.

## [field_operation_pest: 19.0.1.1.0] — 2026-10-10

### Eklendi
- Modül repoya alındı (inceleme + düzeltmelerle).
- `data/ir_sequence_data.xml` — kodun yıllardır aradığı `field.biocidal` serisi (BIO-).
- `migrations/19.0.1.1.0/post-migrate.py` — 8.044 "Yeni" pesticide kaydını numaralar.
- `tests/test_field_operation_pest.py` — 4 test.

### Düzeltildi (inceleme raporu: `field_operation_pest_inceleme_2026-10-10.md`)
- **Modül v19'da kurulamıyordu:** `data/uom_uom_data.xml` var olmayan `uom.product_uom_categ_vol`
  xmlid'ine referans veriyordu (v19'da uom kategorileri XML verisi olarak tanımlı değil; dosyadaki dört kayıt
  da bu yüzden kırıktı) → dosya kaldırıldı. Ölçüm: `-i` → `External ID not found` ile registry çöküyordu.
- **Hiç yüklenmeyen iki dosya:** `pdf/field_pest_pdf.xml` (PDF raporu hiç oluşmuyordu; canlıda pest raporu
  `uzman_field_operation_forms` modülünden geliyor) ve `data/email_template.xml` (şablon DB'de yoktu →
  `send_biocidal()` patlardı) silindi; `send_biocidal()` + `action_send_mail()` kaldırıldı (koşulu olan
  `biocidal` seçeneği hiçbir modülde tanımlı değil).
- **Ölü model:** `models/field_pest_equipment.py` (`field.biocidal.equipment`) `models/__init__.py`'de import
  edilmiyordu, tablo yoktu → silindi.
- **Pesticide referansı:** seri hiç tanımlı olmadığı için 8.044 kaydın tamamı "Yeni" adını taşıyordu.
- **`action_transfer()`:** `ensure_one()` yorumdaydı, yetki kontrolü yoktu ve picking'i forma bağlamıyordu →
  canlıda 0 bağlı sevkiyat. Artık: ensure_one + `forms_user` kontrolü + satır kontrolü + `field_operation_form_id`
  yazımı + `picking_count`/`action_view_picking` ve forma "Delivery" akıllı butonu.
- **v19 kırılması:** `stock.move` oluştururken `name` alanı yok (`KeyError: 'name'`) → kaldırıldı.
- **Standart:** manifest sürümü `19.0.1.1.0`, CRLF → LF, ruff 38 → 0 + `ruff format`, yorumlu ölü bloklar
  (model + pest_type + res_company view) temizlendi.

### Doğrulama
- `soft_gantt_check`: `-i field_operation_pest` → **EXIT=0, 0 ERROR** (öncesi: kurulum çöküyordu).
- `-u field_operation_pest --test-tags /field_operation_pest` → **4/4 test yeşil**.
- ruff 0 ihlal · CRLF 0 · pre-commit 11/11 Passed.
- Canlı etki (uygulanmadan önce ölçüldü): `-u` ile 8.044 kaydın adı `BIO-…` olur ve etiket düzeltmesi iner.

## [field_operation_forms: 19.0.1.1.0] — 2026-10-10

### Eklendi
- Modül repoya alındı (inceleme + düzeltmelerle).
- `tests/test_field_operation_forms.py` — 10 test (9 `TransactionCase` + 1 `HttpCase`), hepsi yeşil.
- `migrations/19.0.1.1.0/post-migrate.py` — ayrışmış operasyon ↔ form bağlarını yeniden hesaplar.

### Düzeltildi (inceleme raporu: `field_operation_forms_inceleme_2026-10-10.md`)
- **Arama çökmesi:** "Customer" kutusunun `filter_domain`'i var olmayan `partner_id` alanına işaret ediyordu
  (`ValueError: Invalid field field.operation.forms.partner_id`) → `customer_id`.
- **Çift bağ:** `field.operation.forms_id` ile `field.operation.forms.operation_id` birbirinden bağımsızdı ve
  canlı veride 200 kayıtta ayrışmıştı; `forms_id` artık `operation_id`'den türetiliyor (compute + store +
  readonly) ve `action_done` bağ yoksa sessizce geçmek yerine `UserError` atıyor.
- **Saha görünürlüğü:** `forms_user_rule` yalnız takım liderini kapsıyordu → atanmış personel kendi işini
  göremiyor, "My Task" filtresi (person_ids.user_id = uid) hiç eşleşmiyordu. Yeni domain:
  `status in ('new','completed') AND (team_leader_id = user.id OR person_ids.user_id = user.id)`; kapanan iş
  listeden çıkmaya devam ediyor. Canlı ölçüm: 4.344 formda lider `person_ids` içinde değildi.
- **Portal yazma hakkı kaldırıldı:** portal grubu artık yalnız okuyor; imza yazımı denetleyiciden `sudo()` +
  sabit alan listesiyle (`_portal_sign_customer` / `_portal_sign_staff`) yapılıyor ve yük base64 olarak
  doğrulanıyor. Ölçüm: portal kullanıcısı `status`, `solution` ve `staff_signature` yazabiliyordu.
- **Mükerrer form:** `action_create_forms` her basışta yeni form üretiyordu (canlı: 24 operasyonda >1 form,
  61 operasyonsuz form) → mükerrer guard + sunucu tarafı yetki kontrolü (`AccessError`).
- **Sunucu tarafı yetki:** durum aksiyonları yalnız view'daki `groups=` ile sınırlıydı; artık metot içinde
  kontrol var (`AccessError`), `action_done`'un operasyona yazımı `sudo()` + sabit alan listesiyle.
- **`_signed_on`:** `fields.Date.today()` bir `Datetime` alana yazılıyordu (gece yarısı) → `Datetime.now()`.
- **Portal breadcrumb:** kayıt id'si olmayan ve token'ı düşüren bir URL'e gidiyordu → id + token korunuyor.
- **Standart:** manifest `description` + boş anahtarlar kaldırıldı; CRLF → LF, eksik satır sonları, ruff
  25 → 0 ihlal + `ruff format`; yorumlu ölü bloklar (2 view + controller + şablon) ve kullanılmayan import'lar
  silindi; kod içindeki Türkçe hata mesajı İngilizce; menü adı "Filed Forms" → "Field Forms"; etiket
  çakışmaları giderildi (`Service Type Code`, `Created By User`).

### Karar
- Saha çalışanı kendine **atanmış veya lideri olduğu** formu görür; iş kapandığında (`done`/`cancel`) form
  listenin dışına çıkar (kullanıcı kararı — mevcut davranış korunarak kapsam genişletildi).
- Portal **salt-okunur**; imza yazımı uçlardan yapılır (kullanıcı kararı).
- Boş e-posta şablonu, `internal_notes` alanı ve kullanılmayan `pdf_header_footer.xml` şablonu bilinçli olarak
  dokunulmadı (içerik/kaldırma kararı bekliyor).

### Doğrulama
- `soft_gantt_check`: `-u field_operation_forms --test-tags /field_operation_forms` → **10/10 test yeşil**,
  0 failed/0 error; kurulumda etiket uyarısı yok.
- Migration gerçek veriyle denendi: `forms_id` SQL ile boşaltılıp sürüm düşürüldü → `-u` → bağ en yeni forma
  yeniden hesaplandı.
- ruff 0 ihlal · CRLF 0 · pre-commit 11/11 Passed.
- Canlı etki (uygulanmadan önce ölçüldü): 223 operasyonun `forms_id`'si değişir (~200 yanlış bağ temizlenir,
  ~23 eksik bağ doğru forma bağlanır); forms_user'ın görebildiği kayıt sayısı 145 (kapsam: atanmış personel dahil).

## [field_operation_invoice: 19.0.1.0.1] — 2026-10-10

### Eklendi
- Modül repoya alındı (inceleme + düzeltmelerle).
- `tests/test_field_operation_invoice.py` — 8 test, hepsi yeşil.

### Düzeltildi (inceleme raporu: `field_operation_invoice_inceleme_2026-10-10.md`)
- **Ölü `action_cancel` override'ı:** Odoo 19'da `account.move.action_cancel` yok (yalnız
  `action_post`/`button_draft`/`button_cancel`); metot hiç çağrılmıyordu ve "iptalde servisin bağını
  kopar" niyeti hiç gerçekleşmiyordu. Ölçüldü: `button_cancel()` sonrası `account_move_id` bağlı
  kalıyordu. Override kaldırıldı; bağın iptalde korunması bilinçli davranış olarak belgelendi (test 3).
- **Silmede bayat `invoicing`:** m2o cascade'i bağ kolonunu doğrudan SQL'de boşalttığı için servisin
  saklanan `invoicing` alanı "Billed" olarak kalıyordu; `unlink` artık bağı silmeden önce ORM üzerinden
  boşaltıyor (test 4).
- **Konsolide sihirbazda mükerrer fatura:** kontrol yalnız `default_get`'te olduğu için bayat bir
  sihirbaz aynı servis için ikinci fatura üretip bağı sessizce başka faturaya taşıyabiliyordu (ölçüldü).
  Kontrol `_check_operations()` ile `action_create_invoice` içinde de çalışıyor; bağ artık satırlardan
  (`line_ids.operation_id`) türetiliyor (test 7).
- **Alan sözleşmesi:** `invoicing` (elle girilen değerin hesap tarafından ezilebileceği) ve `payment`
  (faturayla senkronize edilmeyen, elle tutulan alan) `help` metinleriyle belgelendi.
- **Standart:** manifestteki gömülü `description` ve boş `demo`/`assets`/`external_dependencies`
  kaldırıldı; CRLF → LF, eksik satır sonları, ruff 22 → 0 ihlal + `ruff format`; iki view'daki
  yorumlanmış ölü bloklar ve kullanılmayan `operations_by_move` sözlüğü silindi; README'den yerel yol
  ve bayat dosya sayısı çıkarıldı; yorumlar İngilizce.

### Karar
- İptal edilen faturaya servis bağlı **kalır** (kullanıcı kararı): geçmiş servis kaydından okunabilir.
- `payment` alanı elle tutulmaya devam eder; `account.move.payment_state` ile senkronlanmaz.
- `field_operation_sale` başlık alanına (`account.move.field_operation_id`), bu modül satır alanına
  (`account.move.line.field_operation_id`) yazıyor — hizalama suite genelinde ayrı karar.

### Doğrulama
- `soft_gantt_check`: `-i field_operation_invoice` (EXIT=0) ve
  `-u field_operation_invoice --test-tags /field_operation_invoice` → **8/8 test yeşil, 0 failed/error**.
- ruff 0 ihlal · `ruff format` temiz · pre-commit tümü Passed.

## [field_operation_sale: 19.0.1.0.1] — 2026-10-09

### Eklendi
- Modül repoya alındı (daha önce repoda değildi).
- `tests/test_field_operation_sale.py` — 6 test: wizard akışı (sipariş + satır + iki yönlü bağ + sayaçlar),
  müşterisiz servis reddi, modül grubu reddi (wizard ve `create_sale_service`), fatura referansı (iki bağ
  yönü), satır başına servis + çift kayıt koruması + gerçek `start_date`.

### Düzeltildi (inceleme raporu: `field_operation_sale_inceleme_2026-10-09.md`)
- **Bağımlılıksız sayaçlar:** `sale.order.field_operation_count` artık `field_operation_ids` one2many'sine
  bağlı — dekoratör yorum satırındaydı, sayaç hiç tetiklenmiyordu. `field.operation.sale_count` → `sale_id`.
  `account.move.field_operation_count` kayıt bazlı hesaplanıyor ve
  `@api.depends("line_ids.sale_line_ids.order_id")` aldı; önce tüm kayıtlara tek (toplam) değer yazıyordu.
- **`sale_count` anlamı:** artık `sale_id` dolu ise 1. Önce hep boş kalan `sale.order.field_operation_id`
  sayıldığı için "Sale" butonu bağlı servislerde görünmüyordu. **Görünürlük değişikliği:** buton artık
  satışı olan her serviste çıkıyor.
- **Fatura referansı:** `_prepare_invoice()` `field_operation_id` boşsa ters bağa (`field.operation.sale_id`)
  bakıyor; mevcut siparişlerden kesilen fatura servis referansını alıyor.
- **`date` → `Datetime`:** `create_sale_service` `fields.Datetime.now()` yazıyor (önce `fields.Date.today()`
  ORM tarafından UTC 00:00'a çevriliyordu, servis "bugün 03:00" görünüyordu).
- **Satır adı:** `subject` artık ürün adını iki kez yazmıyor, sonda boşluk bırakmıyor.
- **Wizard:** `self.env.context` (19.0'da deprecated olan `self._context` yerine); varsayılan ürün config
  parametresi doğrulanıyor (bozuk değerde `ValueError` ile açılmıyordu); müşterisiz servis için okunur `UserError`.
- **Yetki:** `action_create_sale` ve `create_sale_service` modül grubunu sunucuda uyguluyor (`AccessError`);
  "Service" butonuna `groups=` eklendi.
- **Çift kayıt koruması:** `create_sale_service` siparişin servisi varsa `UserError` yükseltir.
- **Standart:** manifest gömülü `description` ve boş `demo`/`assets`/`external_dependencies` kaldırıldı;
  `order_types` view'da artık zorunlu değil (DB'de 2 boş kayıt vardı); 6 dosya CRLF→LF; Türkçe docstring'ler
  İngilizce; ruff 8 ihlal → 0.

### Karar
- İki yönlü bağ (`field.operation.sale_id` ↔ `sale.order.field_operation_id`) korundu: tek alana indirmek
  kurulu 12.032 kaydı ve diğer modülleri etkilerdi. `_prepare_invoice` ikisini de okur; `create_sale_service`
  yalnız `sale_id` yazar (n servis tek alana sığmaz), wizard ikisini birlikte.

### Doğrulama
- Scratch DB: `-u field_operation_sale --test-tags /field_operation_sale` → **6 test, 0 failed, 0 error**.
- Kurulu çalışma DB'sinde `-u field_operation_sale` → **0 ERROR / 0 CRITICAL**, `latest_version=19.0.1.0.1`,
  7 view yenilendi, yeni `sale.order.field_operation_ids` alanı yüklendi; öncesinde `pg_dump -Fc` yedeği alındı.

## [field_operation: 19.0.0.1.0] — 2026-10-09

### Düzeltildi
- Tek README: `README.rst` (oca-gen-addon-readme şablonu, onu üreten bir araç yok) kaldırıldı,
  `README.md` tek kaynak. Manifest'teki gömülü `description` kaldırıldı — Odoo 19'da verilirse
  README'yi ezer (`odoo/modules/module.py`).
- Portal PDF indirme başlığı sanitize edildi (ASCII'e indirgeme + tırnak/satır sonu temizliği);
  imza route'undan kullanılmayan parametre kaldırıldı, base64 gövdeye 512 KB üst sınır konuldu.
- `Cancel` / `Draft` durum geçişleri artık modelde de ofis grubuna kapalı: butonlar view'da
  `groups=` ile gizliydi ama yazma yetkisi olan herkes geçişi RPC'den çalıştırabiliyordu.
- `_check_company_auto = True` eklendi (`user_id.check_company` etkisiz durumdaydı).
- `field.operation.team` kısıtı `UserError` yerine `ValidationError` fırlatıyor.
- Modülün paperformat'ı artık sistem varsayılanı ilan edilmiyor (`default=False`).
- `data/module_category.xml` -> `data/res_groups_privilege.xml` (adı içeriğini yanlış anlatıyordu).
- Ölü kod silindi (`planned_date`, `planned_end`, `work_hours`, yorumlanmış `action_send_mail`).
- `_check_team_integrity` kayıt başına 2 sorgu yerine 2 toplu sorgu kullanıyor (N+1).
- Kod içi Türkçe yorumlar İngilizceye çevrildi.
- `t-esc` -> `t-out` (7 yer; Odoo 19'da `t-esc` deprecated), satır sonları LF'e normalleştirildi.

### Test
- 11 test, tamamı geçiyor.
- `test_11` düzeltildi: boş `fields.Json` değeri `False` döner (`[]` değil) — Odoo 19
  `Json.convert_to_cache` boş değeri `None`'a, `convert_to_record` `False`'a çeviriyor.
- `test_02` artık toplu sorguyu ölçüyor: iki kayıt tek `create` ile yazılıp `hr.leave` aramasının
  bir kez çağrıldığı doğrulanıyor.

## [field_operation_gantt_nexgen: 19.0.1.0.0] — 2026-10-07

### Eklendi
- Yeni modül `apps/saha/field_operation_gantt_nexgen`: `field.operation` kayıtlarını
  **`gantt_nex`** görünüm tipinde zaman çizelgesi olarak gösterir (view + action +
  menü, "Field Operation → Schedule"), duruma göre renk ve tamamlanma yüzdesi sunar.
- Sunucu tarafı tek servis: `field.operation.get_timeline_data(range_start, range_end,
  offset, limit, search_domain)` — kayıt kurallarına saygılı (sudo yok), `start_date`/
  `end_date` UTC Datetime penceresiyle kesişen kayıtları döner; istemci tarafı
  `SynGanttAction`'ı genişletip yalnız `loadData()` / `loadMore()`'u geçersiz kılar.
- v1 **salt-okunur**: `can_move`/`can_resize`/`can_delete`/`can_create` kapalı; sürükle-bırak
  ve dışa aktarma kapsam dışı. Arşivli (`active=False`) servisler zaman çizelgesine girmez.
- Bilinen sınır (v1): base'in dışa aktarma düğmeleri yalnız kendi adapter'ını tanıdığı için
  bu zaman çizelgesinde "adapter desteklemiyor" uyarısı verir; düzeltmek base'in exchange
  modelini genişletmeyi gerektirir.
- Doğrulama (scratch DB): modül kuruldu, **9 test 0 failed** (payload/paging, kayıt sözleşmesi,
  pencere kesişimi, geçersiz aralık, grup anahtarı, durum→renk/yüzde, arşiv filtresi);
  base'in kendi 13 testi de geçti.

### Bağımlılık / lisans uyarısı
- Modül **`gantt_base_nexgen`** (NexGen Gantt Base) modülüne bağlıdır; o modül **OPL-1
  (tescilli)** lisanslıdır ve müşteri tarafından ayrıca lisanslanmalıdır. Bu modülün
  kendi kodu **AGPL-3**'tür ve temel modülün kodundan hiçbir satır içermez.

## [field_operation: ekip kanban grafiği] — 2026-10-07

### Düzeltildi
- Ekipler kanban'ındaki haftalık servis grafiği OWL hatası veriyordu:
  `TypeError: Cannot read properties of undefined (reading 'map')`
  (`JournalDashboardGraphField.getLineChartConfig`). Kök neden: `_get_graph_data_batch`
  core'un **v17 öncesi** veri şeklini üretiyordu (`[{'label': 'Week 1', 'value': 26,
  'date_range': ...}]`); v17+ `dashboard_graph` widget'ı `data[0].values` okuyor
  (`web` › `views/fields/journal_dashboard_graph/journal_dashboard_graph_field.js:53`),
  bu yüzden **bugün servisi olan her ekipte** kanban çöküyordu. Veri şekli `account`/`mrp`
  ile aynı sözleşmeye çevrildi:
  `[{'key': 'Services', 'values': [{'x': '14/09', 'y': 26, 'name': '14/09 - 20/09'}, ...],
  'is_sample_data': False}]` — 4 haftalık kova başına tek sorgu korundu.
- `tests/test_field_operation.py`: grafik testi artık **şekli** doğruluyor (tek seri,
  `values` anahtarı, nokta `x`/`y`, boş ekipte dört sıfır nokta) ve widget'ın okumasını
  `json.loads(team.kanban_graph)[0]['values']` ile taklit ediyor. Önceki hâli yalnız
  "4 eleman var" diyerek yanlış sözleşmeyi kilitliyordu.

### Bilinen (bu değişiklikten bağımsız)
- `tests/test_field_operation.py::test_11_partner_statistics_expose_service_counter`
  v19'da kırık: `res.partner.application_statistics` bir `json` alan ve **boşken `False`**
  döndürüyor, test `[]` bekliyor (`assertEqual(company.application_statistics, [])`).
  1 satırlık düzeltme onay bekliyor.

## [soft_gantt: iki katmanlı başlık + ölçek = yakınlaştırma] — 2026-10-07

### Eklendi
- **Başlık iki katman**: üstte kapsayan bant (ay / hafta / gün), altta o ölçeğin ince
  birimi (saat / gün / hafta / ay) + hafta sonu gölgelemesi + **Today** etiketi ve
  bugün çizgisi.
- **Ölçek = yakınlaştırma**: `Gün` → o günün **saatleri** (00:00…23:00), `Hafta` → haftanın
  **günleri** (07 Çar gibi), `Ay` → ayın günleri, `Çeyrek` → haftaları, `Yıl` → ayları.
  Ölçek seçmek pencereyi de o ölçeğin uzunluğuna getirir, böylece hücreler sayılabilir
  kalır (ay + saat ölçeği 744 çizgi olurdu: birim otomatik kabalaştırılır).

## [field_operation_gantt: satır = ekip (group_by)] — 2026-10-07

### Eklendi
- `gantt_soft` görünümüne **`group_by="team_id"`**: satırlar artık kayıt başına değil
  **ekip başına**. Bir ekibin servisleri o satırda **tarih ekseninde** çubuklar olarak
  dizilir (dikeyde ekip, yatayda tarihler = gantt'ın okunma biçimi). Aynı gün çakışan
  servisler satır içinde **şeritlere** (lane) dağıtılır; satır yüksekliği şerit sayısı
  kadar büyür. Satırlar grup adına göre sıralı; grup değeri boş kayıtlar "Not set"
  satırında kalır (kaybolmaz).
- `soft_gantt`'a bu iş için: `group_by` arch niteliği (sunucu whitelist'i + tip
  doğrulaması: tarih/float alanlar "her değer bir satır olur" diye reddedilir), istemci
  ayrıştırıcısında aynı doğrulama, saf `packLanes` şerit paketleyicisi, satır başına
  değişken yükseklik (sanallaştırma yükseklik dizisi ile besleniyor), gruplu satırda
  çubuk metni = kaydın adı (satır zaten ekibi söylüyor).

### Not
- Test: **61 hoot + 28 python**, hepsi geçti (yeni: 4 şerit paketleme, 3 `group_by`
  ayrıştırma, 4 gruplu çizim).

## [field_operation_gantt: tarih penceresi] — 2026-10-07

### Değişti
- `gantt_soft` görünümü artık **takvim penceresi** ile okur (`default_range="month"`):
  13.258 kayıtlık tabloda görünüm yalnız içinde bulunulan ay ile kesişen ~200-400 kaydı
  çeker; `◀ 📅 Ekim 2026 ▶` düğmeleri pencereyi kaydırır, ortadaki düğme bugüne döner.
  `default_order` `desc`'ten `asc`'e alındı (pencere içinde kronolojik okuma);
  `limit="1000"` yalnız güvenlik ağı olarak kaldı.
- Çubuğa tıklamak **detay kartını** açar (tarihler + arch'taki `<field>`'lar + "Aç").
- Sol sütunda `label="partner_id"` → **müşteri** adı.

### Not
- `soft_gantt` (view tipi) bu iş için genişletildi: `default_range` niteliği, `◀ Bugün ▶`
  gezinmesi, many2one etiketlerinin metne çevrilmesi (`[object Object]` hatası),
  grid çizgilerinin tam yüksekliğe yayılması. Test: **50 hoot + 28 python**, hepsi geçti.

## [field_operation_gantt: soft_gantt'e taşındı] — 2026-10-07

### Değişti
- `field_operation_gantt` baştan yazıldı: kendi `fo_gantt` view tipi ve gömülü
  dhtmlxGantt 6.2.3 (GPL-2, 443 KB) kaldırıldı; görünüm artık `soft_gantt`
  (AGPL-3) view tipi üzerindeki tek `<gantt_soft>` kaydıyla çiziliyor.
  Lisans: GPL-2 → AGPL-3 (modül artık müşteriye kapalı dağıtımda lisans yükü doğurmuyor).
- `field.operation` üzerine iki `store=False` hesaplanmış alan eklendi:
  `gantt_progress` (Float, yüzde) ve `gantt_color` (Integer, renk indeksi) —
  status eşlemesi: draft 0/gri, planned 25/teal, progress 50/amber, done 100/yeşil,
  cancel 0/kırmızı. Kolon eklenmez, göç yok.
- `start_date`/`end_date` Datetime olduğu için çizim UTC'de yapılıyor: eski sürümdeki
  yerel saat kayması (UTC+3'te 3 saat, gece yarısına yakın kayıtlarda bir gün) düzeldi.
- Aksiyona `ir.actions.act_window.view` kaydı **eklenmiyor** (pivot ile sequence=5
  çakışıyordu); mod yalnız `view_mode` dizesine eklenir, açılış görünümü `list` kalır.
- `hooks.py` uninstall hook'u korundu ve daraltıldı: yalnız
  `field_operation.action_field_operation` üzerinden `gantt_soft` modunu düşürür.

### Kaldırıldı
- `static/lib/dhtmlxgantt/**` (443 KB), `static/src/fo_gantt_view/**` (5 JS + 2 SCSS),
  `static/src/fo_gantt_view.xml`, modülün kendi `models/ir_ui_view.py`,
  `models/ir_act_window.py`, `static/tests/**` (view tipi davranışı artık `soft_gantt`'ın
  testlerinde) ve yerel-saat çevirisi yapan `parseGanttDate`.

### Test
- Yeni: `tests/test_gantt_view.py` — görünümün çözülmesi, arch alan adları, aksiyonun
  `gantt_soft` modu, açılış görünümünün `list` kalması, 5 durum için ilerleme ve renk,
  uninstall hook'unun modu düşürmesi.
- Silinen `tests/test_ir_ui_view.py` `assertRaises(ValueError)` bekliyordu; core v19
  `_raise_view_error` **ValidationError** atıyor, yani 5 testin 2'si düşerdi (modül hiç
  kurulmadığı için fark edilmemişti). Arch doğrulaması artık `soft_gantt`'ta test ediliyor.

## [Kişi istatistik rozeti] — 2026-10-04

### Değişti
- `field_operation`: kişi listesindeki "Stats" hücresine servis sayacı rozeti core hook ile eklendi —
  `res.partner._compute_application_statistics_hook()` override'ı (upstream deseni: `sale`, `crm`,
  `purchase`, `calendar`, `point_of_sale`; hook, compute metodunu ezmenin cache sorununu önlemek için
  vardır). Rozet yalnız `field_operation_count > 0` olan kişilerde eklenir; sayaca alt kişi kayıtları
  da dahildir.
- Rozet içeriği: `iconClass='fa-tasks'`, `value=<sayaç>`, `label='Services'`, `tagClass='o_tag_color_0'`.

### Kaldırıldı
- `field_operation/views/res_partner_view.xml`: `view_partner_list_field_operation` kaydı silindi. Bu
  kayıt `base.view_partner_tree`'yi miras alıp aynı bilgiyi core Contacts listesine ikinci bir kolon
  ("Services" başlığı + aynı etiketli satır butonu) olarak ekliyordu. Rozet yaklaşımı bunu gereksiz
  kılar; core kişi listesini modül dışına taşırmak da gerekmez. Form görünümündeki `oe_stat_button`
  (`field_operation_count`) ve arama filtresi (`field_operation_count > 0`) aynen korunur.

### Test
- `test_11_partner_statistics_expose_service_counter` eklendi: servisi olmayan kişide hücre boş kalır,
  servis eklendiğinde tek kayıt düşer ve değer sayaçla (alt kişi dahil) aynıdır.

## [Portal düzeltmeleri] — 2026-09-27

### Düzeltildi
- **Portal ön-yüz hatası (P1):** `field_operation`, `field_operation_forms` ve `field_operation_contract`
  portal şablonları sale modülünün yerleşim sınıfını (`o_portal_sale_sidebar`) ödünç alıyordu. Bu sınıf
  `sale_management`'ın `sale_update_line_button` interaction'ını da tetikliyor; interaction beklediği
  `table#sales_order_table`'ı bulamayınca `null.dataset` okunuyor ve ziyaretçiye
  `UncaughtPromiseError > TypeError: Cannot read properties of null (reading 'dataset')` düşüyordu.
  Sınıf modül sahipli adla değiştirildi → `o_portal_operation_sidebar`
  (upstream deseni: `account` → `o_portal_invoice_sidebar`, `purchase` → `o_portal_purchase_sidebar`)
  (commit `34bb91b`).
- **Deprecated API:** `field_operation_forms/controllers/operation_forms_portal.py` içindeki 2 çağrı
  `check_access_rights(..., raise_exception=False)` → `has_access()` (18.0'dan beri deprecated).
  Davranış birebir: core shim `raise_exception=False` durumunda zaten `has_access()` çağırıyor
  (aynı commit `34bb91b`).

### Doğrulama
- Kopya DB (canlı verinin kopyası) üzerinde: 3 portal sayfası HTTP 200, sayfa kaynağında eski sınıf 0,
  yeni sınıf 1; `/my` ve `/my/operation_forms` istekleri sonrası logda `DeprecationWarning` 0.
- Core kontrol grubu: `/my/orders/<id>` sayfasında tablo sidebar'ın İÇİNDE → core'da hata yok.

## [Standartlaştırma] — 2026-09-26

### Eklendi
- `README.md` — 21 modülün tamamına kod kanıtlı, Türkçe modül dokümantasyonu (commit `038b35f`)
- `static/description/index.html` — 21 modülde Odoo Apps açıklama sayfası (commit `aa9377a`)
- `.gitignore` — derlenmiş çeviriler (`*.mo`), Python/JS araç önbellekleri, modül içine düşen araç dosyaları
  ve kökte izin verilen araç dosyaları için `**/x !/x` kalıbı (commit `2db12d6`)

### Değişti
- Manifest standardizasyonu (21 dosya, commit `40bb185`):
  - `contributors` ve `images` alanları eklendi (21 modülde eksikti)
  - 16 modülde sürüm 4 haneden 5 haneye çıkarıldı (`19.0.1.0` → `19.0.1.0.0`, Odoo standardı)
  - `field_operation_gantt`: author `Saha Odoo` → `Softteknik Bilişim`, boş `website` dolduruldu
- `field_operation_contract/README.md`: sürüm referansı `19.0.1.0.8` → `19.0.1.0.9` (manifest ile hizalandı)
- Modül README şablonu sadeleştirildi: "Bilinen Sınırlamalar / Teknik Borç" bölümü 20 modülden
  kaldırıldı ve kalan bölümler (8. Test Kapsamı, 9. Geliştirici Notları) yeniden numaralandı.
  README'ler artık modülün ne yaptığını anlatır; bulgu takibi repo dışında yapılır.
  (`field_operation_contract/README.md` elle yazılmış mevcut doküman olduğu için dokunulmadı.)

### Kaldırıldı
- Git izlemesinden çıkarıldı: 7 modülde `i18n/tr.mo` (Odoo `.po`'dan üretir, kaynak dosya değildir).
  Dosyalar diskte kaldı; geçmiş yeniden yazılmadı.
