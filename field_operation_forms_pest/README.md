# Field Operation Forms Pest

> `field_operation_forms` için bağımsız pest sekmesi ve stok teslimat akışı.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.5.0`

## Kapsam

- `field.operation.forms.pest` form satırları ve `BIO-F-` sequence'i
- Form üzerinde saklanan biyosidal başlıklar ve zararlı türleri
- Stok teslimat alanları, `action_transfer` ve teslimat smart button'ı
- Forms grupları için ACL, atama ve multi-company record rule'ları
- `stock.move` / `stock.picking` üzerindeki form bağlantıları

Form akışı operation oluşturmaz veya operation verisini değiştirmez. Form
silindiğinde form satırları cascade silinir.

## Bağımlılıklar

- `field_operation_forms`
- `field_operation_pest_common`
- `stock`

`field_operation_pest` bağımlılığı yoktur. Ortak katalog ve ürün/şirket
metadata'sı common modülde kaldığı için operation modülü kaldırıldığında forms
akışı ve mevcut veriler korunur. Modül `auto_install=False` olarak kurulur.

## Veri Geçişi

Bu modül legacy veri kopyalamaz. Eski `field_operation_pesticide` satırlarının
yeni form modeline aktarılması, snapshot alma ve doğrulama müşteriye özel
migration paketinin sorumluluğundadır. Eski operation modülü ancak veri geçişi
ve forms testleri doğrulandıktan sonra kaldırılmalıdır.

`19.0.1.4.0` ortak varlıkları `field_operation_pest_common` sahipliğine ayırır.

## Testler

```bash
odoo-bin -c conf -d <test_db> -i field_operation_forms_pest \
  --test-enable --stop-after-init
```
