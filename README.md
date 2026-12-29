# saha — Saha Operasyon Modülleri

Softteknik Bilişim'in saha servis operasyon suite'i — Odoo 19 Community modülleri.

Lisans: AGPL-3 · Yazar: Softteknik Bilişim · Kod ve docstring İngilizce, doküman Türkçe

## Modüller

| Modül | Ne yapar |
|---|---|
| `field_operation` | İş kaydı, ekip/bölge planlama, durum akışı, portal erişimi, PDF servis teslim formu |
| `field_operation_api` | Mobil API: token'lı `/api/mobile/v1` uçları (oturum, iş listesi, push); Flutter/JSON istemciler |
| `field_operation_mobile_demo` | Mobil API'yi boş veritabanında denemek için demo veri (2 saha personeli, 1 ofis, 12 iş/form) |
| `field_operation_sale` | Servis ↔ satış köprüsü: işten satış siparişi üretimi (wizard), sipariş satırlarından servis üretimi, fatura servis referansı |
| `field_operation_invoice` | Servis ↔ fatura köprüsü: tekli ve konsolide (çoklu) fatura sihirbazı, iş ↔ fatura çift yönlü bağ, faturalama/ödeme rozetleri |
| `field_operation_forms` | Servis ↔ form köprüsü: işten otomatik form üretimi, ekip/atanan personel görünürlüğü, müşteri + personel e-imzası (portal), durum akışı |
| `field_operation_forms_ext` | Servis formuna harita/konum kısayolları: `service_latitude`/`service_longitude`, adresten haritada açma ve `geo_localize` ile adres konumlandırma (yeni model yok) |
| `field_operation_forms_api` | Formlar için mobil API (`/api/mobile/v1/forms*`, `meta/forms*`, `meta/service-types`): form kuyruğu, şema, kaydetme, imza, tamamla; `field_operation_api` + `field_operation_forms` üzerine kurulur |
| `field_operation_pest_common` | Operation ve forms pest akışlarının ortak zararlı türü kataloğu, servis tipi ve biyosidal ürün/şirket metadata'sı |
| `field_operation_pest` | Operation pest detayları ve pesticide satırları (BIO- serisi), operation PDF'i |
| `field_operation_pest_analysis` | Salt-okunur pest trend analizi: servis/tür pivot ve graph'ları, UoM-aware ilaç tüketimi, veri kalitesi ve dönemsel PDF raporu |
| `field_operation_pest_ipm` | Entegre zararlı yönetimi (IPM): müşteri tesisi/kroki, izleme istasyonu + eşik + QR, istasyon tespitleri, eşik aşım listesi, müşteri/lokasyon bazlı tür × dönem pivot/graph analizi (zararlı alt türleriyle) ve PDF trend raporu |
| `field_operation_forms_pest` | Bağımsız form pest satırları (BIO-F- serisi), biyosidal form alanları ve stok sevkiyatı |
| `field_operation_disinfect_common` | Operation ve forms dezenfeksiyon akışlarının ortak ürün kataloğu, servis tipi ve şirket metadata'sı |
| `field_operation_disinfect` | Operation dezenfeksiyon satırları (DIS- serisi), PH/CL ölçümleri ve operation PDF'i |
| `field_operation_forms_disinfect` | Bağımsız form dezenfeksiyon satırları (DIS-F- serisi), PH/CL ölçümleri, form PDF'i ve e-postası |
| `field_operation_forms_grease_duct` | Bağımsız form yağlı kanal temizliği: davlumbaz/kanal/filtre ölçüm satırları, erişim durumu, sertifika numarası ve temizlik sertifikası PDF'i |
| `field_operation_contract` | Sözleşme yönetimi: satır/servis planı, tekrarlayan üretim (cron + manuel), siparişten sözleşmeye dönüşüm, portal (görüntüleme + imza + PDF), müşteri imzası |
| `field_operation_repeat` | Tekrarlı saha operasyonu motoru: `service.repeat.wizard` (kaynak servisten periyot üretimi, `generated_status`, `skip_existing`, tarih önizlemesi) + `parent_id`/`child_ids` seri bağlantısı; seri kaydırma yapmaz |
| `field_operation_contract_repeat` | Sözleşmeden elle toplu tekrarlayan iş üretimi: rrule sihirbazı (günlük/haftalık/aylık/yıllık, `count`/`until`), saat dilimi dönüşümü, mükerrer atlama, 500 kayıt sınırı; `group_field_operation_recurring` grubuna açık |
| `field_operation_contractor` | Taşeron işleri: taşeron partner + sorumlu kullanıcı + main/sub tip, müşteri bağlantısı, saha operasyonunda taşeron ataması, partner formunda smart buton |
| `field_operation_agreement` | Sözleşme (agreement) yönetimi: tip/durum/tarih/tutar, imza + PDF çıktısı, şablon + değişken yer tutucuları (`{{1}}`), bağlı saha operasyonları, günlük süre-bitimi cron'u (kapalı kurulur) |
| `field_operation_attendance` | Aylık puantaj raporu: ay/yıl seçimi, personel bazlı gün ve saat dağılımı (dönem sınırında kırpılır), hafta sonu ayrımı, PDF + Excel (xlsxwriter) / CSV çıktısı |
| `field_operation_geolocation` | Takım konum takibi: harita sağlayıcı ayarları (`maps.website`, anahtar maskeli), takım GPS alanları, konum geçmişi (kayıt kuralıyla korunur), tarayıcı takibi (OWL 2) + günlük adres→koordinat cron'u (kapalı kurulur) |
| `field_operation_geolocation_board` | "Günün Rotaları" panosu: takım renkli rotalar, numaralı duraklar, canlı takım konumu, filtreli takım listesi; `soft_web_map` ister, elle kurulur (`auto_install=False`) |
| `field_operation_map` | `field.operation` için harita görünümü (Leaflet; görünüm tipi **dış bağımlılık** `soft_web_map`'ten gelir) + adres gösterim alanı; kaldırmada aksiyonu temizleyen dar kapsamlı hook |
| `field_operation_machine` | Makine/varlık yönetimi: makine kartı, garanti-sigorta bitiş takibi, periyodik bakım planı (4 cron), yedek parça kullanımı ve stok düşümü, `MACHINE:` içerikli QR kod üretimi |
| `field_operation_report` | Salt-okunur raporlama katmanı: `report_date`/`person_count`/`duration_per_person` rapor alanları, Saha Hizmet Analizi pivot/graph, veri kalitesi listesi, takım ve iş dökümü PDF'leri |
| `field_operation_worker` | Saha personeli arayüzü: worker'a özgü liste/kanban/form görünümleri + "My Jobs" filtresi + worker grubuna görünür menü (görünürlük base `rule_service_worker` kayıt kuralıyla) |
| `field_operation_gantt` | `field.operation` için Gantt (zaman çizelgesi) görünümü — görünüm tipi **dış bağımlılık** `soft_gantt`'tan gelir; duruma göre renk/ilerleme, ay penceresi, ekibe göre satırlar, sürükle-bırak yeniden planlama; `view_mode`'a mod **ekler** (sibling'ların modlarını düşürmez) |
| `field_operation_stock` | Sarf tüketimi: servis formunda sarf satırları (SL serisi, `editable` liste), tüketim tipi (servise dahil / garanti), onayda tek outgoing transfer ile gerçek stok çıkışı, iş bazlı parasal maliyet toplamları |
| `field_operation_whatsapp` | Müşteriye WhatsApp mesajı **açan** sihirbaz (gerçek API yok, deep-link: mobil `api.whatsapp.com` / masaüstü `web.whatsapp.com`), `{yer tutucu}` şablonları (bilinmeyen tutucu kayıtta reddedilir), kullanıcı saat diliminden bağımsız; servis raporu linki **access_token'lı** ek olarak; mesaj günlüğü **şirket kuralıyla** ayrılmış, silme yöneticide |
| `field_operation_holiday` | İzin ↔ saha köprüsü: onaylı iznin **her günü** için "İzinli" servis tipinde bir iş (personel + izin bağlantısı ile); izin iptal/silinince işler kalkar, tarih değişip yeniden onaylanınca yeniden üretilir; izin-çakışma kontrolünü de kendisi sağlar (çekirdek `field_operation` artık `hr_holidays`'e bağımlı değil) |
| `field_operation_grease_duct` | Yağlı kanal temizliği: davlumbaz/dikey-yatay kanal/filtre ölçüm satırları (adet + metre), erişim durumu ve notu, sonraki temizlik tarihi, `GRD-<yıl>-` sertifika numarası ve **değerleri basan** sertifika PDF'i (müşteri, teknisyenler, ölçüm tablosu, imzalar) |
| `field_operation_flue` | Baca temizliği raporu (İBD-10001): baca kimlik alanları (kategori/ısıtma cihazı, yakıt, baca türü, yapı cinsi), ölçüm satırları (davlumbaz/kanal/fan/kontrol kapağı/filtre/fırın), otomatik 10 maddelik EVET/HAYIR kontrol listesi, `FLU-<yıl>-` rapor numarası, yetkili belge bilgileri ve **değerleri basan** rapor PDF'i |
| `field_operation_cost` | Servis maliyeti: `field.operation.cost.line` satırları (işçilik/malzeme/taşeron/araç/other), atanan personel + `hourly_cost` üzerinden otomatik yenileme, tip bazlı toplamlar, ciro-kâr-marj ve maliyet analizi pivot/graph; maliyet alanları `service_group_all`'a kapalı |
| `field_operation_timesheet` | Personel bazlı zaman satırları (`field.operation.time.line`): planlamadan öneri, ofis onayı ve onaylı satır kilidi, draft/onaylı/beklenen saat toplamları, `hr_attendance` ile ay sonu saha saati ↔ puantaj karşılaştırması |
| `field_operation_resequence` | Referans sıkılaştırma: aktif + arşiv iş kayıtlarını `create_date`/`id` sırasıyla `1..N` yeniden numaralayan ve seri sayacını `N + 1`'e çeken Head Office sihirbazı (`service_group_all`); erişilemeyen şirket veya kaydı gizleyen kural varsa reddeder |

## Sürüm düzeni

Odoo sürümleri **branch** ile ayrılır; modüller repo kökünde durur:

    19.0   aktif sürüm
    20.0   sıradaki sürüm

Yeni sürüm açmak: `git checkout -b 20.0`, modülleri uyarla, push. Eski branch dokunulmadan kalır.

Bir modülü alt dizine koyarsan o dizini de `addons_path`'e eklemen gerekir: Odoo addons yolunun
yalnız *birinci seviye* alt dizinlerini modül sayar, özyinelemeli taramaz.

## Kurulum

Modül dizinini `addons_path`'e ekleyip uygulama listesini güncelle:

    odoo-bin -c <odoo.conf> -d <db> -u field_operation

## Test

    odoo-bin -c <odoo.conf> -d <test_db> -u field_operation \
        --stop-after-init --test-tags /field_operation

Sonucu log'dan oku: `odoo.tests.result: N failed, M error(s) of K tests`.

## Araçlar

- `.editorconfig` — satır sonu LF, 4 boşluk girinti, sonda boşluk yok, sonda satır sonu.
- `ruff.toml` — ruff: bugbear (`B`), döngü karmaşıklığı (`C90`), uzun satır (`E501`),
  import sırası (`I`), pyupgrade (`UP`).
- `.pre-commit-config.yaml` — commit öncesi kontrol (boşluk/satır sonu, XML kontrolü,
  `ruff` + `ruff-format`). Etkinleştirmek için:

      pip install pre-commit     # ya da: uv tool install pre-commit
      pre-commit install
      pre-commit run --all-files

## Kod kuralları

1. Kod ve docstring İngilizce; doküman/README Türkçe olabilir.
2. Tek README: modül açıklaması README'de tutulur, manifest'e `description` yazılmaz (Odoo 19'da
   manifest `description` verilirse README'yi ezer).
3. `attrs` kullanılmaz (Odoo 17'de kaldırıldı); `t-esc` / `t-raw` yerine `t-out`.
4. Yeni model varsa `security/ir.model.access.csv` zorunlu; kayıt kuralları `security/*.xml`.
5. Her modülde `tests/` altında en az bir test.
6. Satır sonu LF (`.gitattributes`), girinti boşluk, sonda boşluk yok.
7. Sürüm `19.0.<major>.<minor>.<patch>`; sürüm yalnız manifestte tutulur.
8. Yorumlanmış ölü kod bırakılmaz (geçmiş git'te duruyor); yorum yalnızca *neden*i anlatır.