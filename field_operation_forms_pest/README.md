# Field Operation Forms Pest

> `field_operation_forms` için bağımsız pest sekmesi ve stok teslimat akışı.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.0.0`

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

## Modül Yapısı

- `security/`: ACL ve record rule'lar
- `data/`: form satırı sequence'i
- `models/`, `views/`, `tests/`: model, form görünümü ve testler

## Bağımsız Kurulum ve Yükseltme

Modül kendi modelini, form görünümünü, security kayıtlarını, sequence'ini ve
stok bağlantılarını birlikte kurar. `hooks.py` kullanmaz ve
`field_operation_pest` modülünden XMLID veya veri taşıma yapmaz.

İlerideki sürüm yükseltmeleri yalnız bu modülün kendi `migrations/` klasöründe
yönetilir.

## Testler

```bash
odoo-bin -c conf -d <test_db> -i field_operation_forms_pest \
  --test-enable --stop-after-init
```
