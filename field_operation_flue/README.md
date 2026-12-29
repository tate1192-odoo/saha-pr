# Field Operation Flue

> Saha operasyonları için baca temizliği kaydı: baca kimlik alanları, ölçüm satırları,
> 10 maddelik EVET/HAYIR kontrol listesi ve müşteriye verilen **Baca Temizlik Raporu**
> (İBD-10001) çıktısı.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.0.0`
> Modül: `field_operation_flue` · 2 yeni model içerir

## 1. Genel Bakış

`field.operation` (saha operasyonu) kaydına baca temizliği boyutunu ekler: baca kimlik
alanları, ölçüm satırları, otomatik yüklenen kontrol listesi, rapor numarası, sonraki
temizlik tarihi, yetkili belge bilgileri ve bu değerleri **rapor olarak basan** QWeb PDF
çıktısı.

- `field.operation.flue.line` — ölçüm satırı: `operation_id`, `system` (davlumbaz /
  yatay kanal / dikey kanal / fan / kontrol kapağı / filtre / fırın / diğer), `measure`
  (serbest ölçü, ör. `3+1 MT`), `quantity`, `note`
- `field.operation.flue.check` — kontrol listesi satırı: `operation_id`, `item`
  (formun 10 sorusu), `result` (Evet / Hayır)
- `field.operation` üzerine: `flue_no`, `flue_authorization_no`,
  `flue_gas_installation_no`, `flue_category`, `flue_heating_device`, `flue_fuel_type`,
  `flue_type`, `flue_structure`, `flue_line_ids`, `flue_check_ids`,
  `flue_next_cleaning_date`, `flue_work_not_done`, `flue_vehicle_plate`,
  `flue_officer_cert_no`, `flue_officer_cert_valid_until`, `flue_officer_phone`
- `field.operation.type` seçimine `flue` değeri; form alanları yalnız bu tip seçilince görünür
- Rapor PDF'i (`Flue Cleaning Report`) operasyon üzerinden yazdırılır

Operasyon merkezli bu modül `field_operation_forms` gerektirmez.

Kapsam dışı: otomatik yenileme/cron kurmaz, portal denetleyicisi tanımlamaz, e-posta şablonu
göndermez, ürün/stok entegrasyonu içermez.

## 2. Bağımlılıklar

| Modül | Neden |
|---|---|
| `field_operation` | `field.operation`, `field.operation.type` ve `service_group_*` grupları |

## 3. Modeller

| Model | Tür | İçerik |
|---|---|---|
| `field.operation.flue.line` | **Yeni**, `_order = "sequence, id"` | `operation_id` (cascade), `company_id` (related), `system`, `measure`, `quantity`, `note` |
| `field.operation.flue.check` | **Yeni**, `_order = "sequence, id"` | `operation_id` (cascade), `company_id` (related), `item`, `result`; `(operation_id, item)` tekil |
| `field.operation` | Genişletme | baca kimlik alanları, `flue_line_ids`, `flue_check_ids`, `flue_no` (sequence, readonly) |
| `field.operation.type` | Genişletme | `type` seçimine `flue` |

### Rapor numarası

`ir.sequence` kodu `field.flue`, prefix `FLU-<yıl>-`, 4 hane. Numara yalnız servis tipi
`flue` olan operasyonlara atanır: `create` sırasında tip bacaysa, sonradan tip
değiştirildiğinde `write` içinde atanır. Başka servis tiplerinde alan boş kalır.

### Kontrol listesi

Formun 10 sorusu (`field_operation_flue/models/field_operation_flue_check.py` içindeki
`FLUE_CHECK_ITEMS`) servis tipi `flue` olan operasyonda `create` sırasında otomatik
oluşturulur; tip sonradan `flue` yapıldığında eksik maddeler `write` içinde tamamlanır
(`_ensure_flue_checklist`). Mevcut cevaplar korunur, yalnız eksik maddeler eklenir.

Maddeler: baca çapı min. 13 cm / en yakın yüksek engelden en az 6 m uzakta / baca başlığı
mevcut / çatı mahyasını 0.80 m geçiyor / çatlak, kusma, kesit daralması yok / çekiş testi
yapıldı-uygun / cihazın bulunduğu mahalde menfez var / bağlantı noktası izolasyonu yapıldı /
baca temizliği yapıldı / baca kullanıma uygun.

## 4. Güvenlik

- `security/ir.model.access.csv`: `service_group_worker` (okuma/yazma/oluşturma),
  `service_group_user` ve `service_group_manager` (tam yetki) — iki yeni model için
- `security/flue_security.xml`: kullanıcı yalnız kendi ekibinin/atanmış olduğu
  operasyonların satırlarını görür, ofis kullanıcıları ve yönetici tümünü görür, satırlar
  `company_id` ile şirkete izole edilir

## 5. Rapor Çıktısı

`field.operation` üzerinden **Print → Flue Cleaning Report**. Basılan değerler:

1. Rapor no, yetki belge no, işe başlama/bitiş tarih-saat (`start_date`, `end_date`)
2. Müşteri, sözleşme kontağı ve telefonu (`contact_id`, `contact_mobile`), adres
   (`address_id`), doğalgaz tesis no
3. Teknisyenler (operasyonun `person_ids` alanı)
4. Baca bilgileri: kategori + ısıtma cihazı, yakıt türü, baca türü, baca yapı cinsi
5. Ölçüm tablosu: sistem / ölçü / adet / not
6. Kontrol listesi: 10 madde + Evet/No sütunları (`X` işareti)
7. Yapılamayan işler ve nedenleri, sonraki temizlik tarihi
8. Baca temizleme yetkilisi: ad (`staff_signed_by`), belge no, belge geçerlilik tarihi, telefon
9. Firma: ad, telefon, e-posta (`company_id`), araç plaka no
10. Personel ve müşteri imzaları (operasyonun imza alanları)

Şablonlar: `report/flue_templates.xml`, rapor aksiyonu: `report/flue_reports.xml`.

## 6. Testler

`tests/test_field_operation_flue.py`, `post_install` etiketli, 7 test:

- Baca operasyonuna `FLU-` numarası atanması, diğer tiplerde boş kalması
- Tip sonradan değiştirildiğinde numaranın ve kontrol listesinin tamamlanması
- Kontrol listesinin 10 maddeyi 1–10 sırasıyla içermesi
- Raporun müşteri, kontak, telefon, rapor no, yapılamayan iş ve ölçüm değerlerini basması (HTML)
- Türkçe etiketlerle basılması — test `tr_TR` dilini kendisi aktive edip çevirileri yükler
  (`_activate_and_install_lang`), taze veritabanında da yeşil
- PDF üretimi: `wkhtmltopdf` mock'lanır, ortama bağlı kırmızı yok

Çalıştırma:

```
odoo-bin -c <conf> -d <db> -u field_operation_flue --test-tags /field_operation_flue --stop-after-init
```

## 7. Çeviri

`i18n/tr.po` (Türkçe) ve `i18n/field_operation_flue.pot` (şablon) dahildir. Rapor
başlıkları, tablo kolonları, kontrol listesi maddeleri ve seçim etiketleri Türkçeye
çevrilmiştir.
