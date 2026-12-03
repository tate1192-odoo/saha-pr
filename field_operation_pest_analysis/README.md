# Field Operation Pest Analysis

Haşere kontrolü (pest) servisleri için salt-okunur trend analizi katmanı.
Softteknik Bilişim · Odoo 19 · AGPL-3

## 1. Genel Bakış

`field_operation_pest` modülünün kaydettiği haşere türü, biyosidal uygulama
başlıkları ve ilaç satırlarını analiz edilebilir hâle getirir. Analiz ekranları
kayıt oluşturma, düzenleme ve silmeye kapalıdır; iş akışını veya durum
alanlarını değiştirmez. Yalnız analiz için gereken stored türetilmiş alanları
hesaplar.

- **Pest Kontrol Analizi** (`field.operation` pivot/graph/list): haşere türü ×
  dönem kırılımında servis sayısı; isteğe bağlı ilaç satırı sayısı ölçüsü.
- **İlaç Tüketimi** (`field.operation.pesticide` pivot/graph/list): ürün ve
  satır UoM'si × ay miktar toplamı, ekip ve müşteri filtreleri. Pivot kök
  genel toplam satırı gösterilmez; miktarlar ürün/UoM satırlarından okunur.
- **Pest Veri Kalitesi**: haşere türü veya ilaç satırı boş olan pest servisleri
  (yönetici menüsü).
- **Pest Trend Raporu (PDF)**: dönem × tür matrisi, tür dağılımı, müşteri
  mükerrerliği (tekrar oranı, yeni/gelen müşteri, ortalama servis aralığı, en
  çok servis alan 10 müşteri), ilaç tüketimi ve veri kalitesi özeti.

## 2. Ön koşullar

- `field_operation_pest` — pest detayları ve ilaç satırları.
- `field_operation_report` — `report_date` gruplama alanı (şirket saat
  diliminde kesilen takvim günü). Bu modül kendi tarih alanını tanımlamaz;
  raporlama katmanının alanını kullanır ki aynı soruya iki cevap olmasın.

## 3. Metrik tanımları

- **Kapsam**: `service_type_id.type = 'pest'` olan ve `report_date` değeri
  seçilen dönemde kalan servisler. İptal (`cancel`) varsayılan olarak
  dışarıdadır; sihirbazdan dâhil edilebilir.
- **Dönem**: ay (varsayılan), çeyrek veya yıl. Veri olmayan dönemler sıfır
  olarak görünür; trend çizgisi delikli olmaz.
- **Tür kırılımı**: bir servis birden fazla haşere türü taşıyorsa her türde bir
  kez sayılır. Bu yüzden tür satırlarının toplamı servis toplamından büyük
  olabilir; raporda iki rakam ayrı gösterilir.
- **Mükerrer oran**: dönem içinde aynı müşteriye birden fazla servis verilen
  müşteri sayısı / hizmet verilen müşteri sayısı.
- **Yeni / gelen müşteri**: dönemden önce aynı müşteriye pest servisi varsa
  "gelen" (returning), yoksa "yeni".
- **Ortalama aralık**: dönem içinde birden fazla servis alan müşterilerin ilk ve
  son servisi arasındaki gün farkının servis aralığı sayısına bölümü; dönem
  geneli ortalaması alınır.
- **İlaç tüketimi**: ilaç satırındaki `product_qty` toplamı, `product_id` ve
  satırın `product_uom` değeri birlikte gruplanarak hesaplanır. Liste footer'ında
  veya pivot kök satırında farklı birimler tek toplamda birleştirilmez.
- **İlaç satırı dönemi**: satır, bağlı olduğu operasyonun `report_date`
  alanından türetilir; bu modül alanı satıra related + stored olarak ekler.

## 4. Veri kalitesi notu

Haşere türü alanı (`pest_type_ids`) eski veritabanlarında büyük ölçüde boş
olabilir. Modül bu yüzden tür seçimini **zorunlu yapmaz** (mevcut, legacy ve
portal akışlarını kırmamak için); bunun yerine:

- türsüz servisler raporda "Without Pest Type" sayacında ve **Pest Veri
  Kalitesi** ekranında görünür,
- sihirbaz, dönemde türsüz servis varsa uyarı gösterir.

Zorunluluk istenirse `pest_type_ids` üzerine `required=True` eklemek yeterlidir
ancak form dışı (RPC, portal, import) akışlar da etkilenir.

## 5. Kurulum ve test

    odoo-bin -d <db> -i field_operation_pest_analysis --stop-after-init

    odoo-bin -d <db> -u field_operation_pest_analysis --test-enable \
        --test-tags /field_operation_pest_analysis --stop-after-init

Python suite'i 18 test içerir. Aynı veritabanında, modül güncellemesi ayrı
çalıştırıldıktan sonra üç HOOT testi de çalıştırılır:

    odoo-bin -d <db> --test-enable \
        --test-tags '/web:WebSuite.test_unit_desktop[@field_operation_pest_analysis]' \
        --stop-after-init

## 6. Sınırlar

- Rapor, dönemdeki tüm pest servislerini ve ilaç satırlarını okur; çok geniş
  dönemlerde (yıllar) PDF üretimi uzayabilir. Trend için 12 aylık varsayılan
  dönem önerilir.
- Salt-okunur katman: iş akışı/durum alanlarını değiştirmez; analiz için üç
  stored türetilmiş alan hesaplar ve transient sihirbaz kaydı tutar.
