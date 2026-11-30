# Field Operation Forms Disinfect

> `field_operation_forms` için bağımsız dezenfeksiyon sekmesi, PDF ve e-posta.
> Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.0.0`

## Kapsam

- `field.operation.forms.disinfect` form satırları ve `DIS-F-` sequence'i
- Form üzerinde saklanan PH/CL ölçümleri
- İmzalı form PDF'i ve form e-posta şablonu
- Forms grupları için ACL, atama ve multi-company record rule'ları

Form akışı operation oluşturmaz veya operation verisini değiştirmez. Form
silindiğinde form satırları cascade silinir.

## Bağımlılıklar

- `field_operation_forms`
- `field_operation_disinfect_common`

`field_operation_disinfect` bağımlılığı yoktur. Ürün kataloğu ve şirket
sertifika alanı common modülde kaldığı için operation modülü kaldırıldığında
forms akışı ve mevcut veriler korunur. Modül `auto_install=False` olarak kurulur.

## Modül Yapısı

- `security/`: ACL ve record rule'lar
- `data/`: sequence ve e-posta şablonu
- `report/`: QWeb PDF şablonu ve PH/CL eki
- `models/`, `views/`, `tests/`: model, form görünümü ve testler

## Bağımsız Kurulum ve Yükseltme

Modül kendi modelini, form görünümünü, security kayıtlarını, sequence'ini,
PDF'ini ve e-posta şablonunu birlikte kurar. `hooks.py` kullanmaz ve
`field_operation_disinfect` modülünden XMLID veya veri taşıma yapmaz.

İlerideki sürüm yükseltmeleri yalnız bu modülün kendi `migrations/` klasöründe
yönetilir.

## Testler

```bash
odoo-bin -c conf -d <test_db> -i field_operation_forms_disinfect \
  --test-enable --stop-after-init
```
