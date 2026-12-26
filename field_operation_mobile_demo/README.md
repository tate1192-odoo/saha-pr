# Field Operation Mobile Demo

> Boş bir veritabanını mobil istemcilerin uçtan uca sürülebileceği hale getiren
> demo veri tohumu. Softteknik Bilişim · Odoo 19 · AGPL-3 · sürüm `19.0.1.0.0`
> Modül: `apps/saha/field_operation_mobile_demo` · model eklemez, `post_init_hook` ile veri yazar

## 1. Genel Bakış

Kurulumda (`post_init_hook`) tek seferde şunları oluşturur:

- **3 kullanıcı** (hepsi `demo1234` şifreli): `saha@demo.local` ve
  `saha2@demo.local` saha personeli (`service_group_worker` + `forms_user`),
  `ofis@demo.local` ofis yöneticisi (`service_group_user` + `service_group_manager` + `forms_user`).
- **1 ekip**: `DEMO Saha Ekibi` (lider ofis kullanıcısı, üyeler iki saha personeli).
- **6 müşteri** (İstanbul, İzmir, Ankara, Antalya, Trabzon).
- **2 servis tipi**: `general` (İlaçlama) ve `other` (Dezenfeksiyon) — pest /
  dezenfeksiyon eklentileri kurulu olmayan veritabanında da çalışsın diye yalnız
  çekirdek seçim değerleri kullanılır.
- **12 iş** (`field.operation`): 4 tamamlanmış, 1 devam eden, 7 planlı; müşteri,
  ekip, personel ve açıklama dolu.
- **12 servis formu** (`field.operation.forms`): her işe bağlı bir form; bitmiş
  işlerin formu `completed`, diğerleri `new`.

Her kaydın referansında `DEMO` işareti vardır.

## 2. Bağımlılıklar

| Modül | Neden |
|---|---|
| `field_operation` | İş, ekip, servis tipi, partner kayıtları |
| `field_operation_forms` | Servis formu kayıtları |
| `field_operation_api` | İş uygulaması uçları (`/api/mobile/v1/jobs*`) |
| `field_operation_forms_api` | Form uygulaması uçları (`/api/mobile/v1/forms*`) |

## 3. Kurulum

```bash
odoo-bin -c odoo.conf -d <demo_db> -i field_operation_mobile_demo --stop-after-init
```

Uygulama listesinde görünür (`application: False`), `auto_install=False`
olduğundan kendiliğinden kurulmaz. **Yalnız demo/test veritabanında** kurun;
gerçek müşteri veritabanına kurmayın.

Demo hesapları:

| Kullanıcı | Şifre | Rol |
|---|---|---|
| `saha@demo.local` | `demo1234` | Saha personeli (iş + form) |
| `saha2@demo.local` | `demo1234` | Saha personeli (iş + form) |
| `ofis@demo.local` | `demo1234` | Ofis yöneticisi |

## 4. Kapsam Dışı

- Silme / geri alma sihirbazı yoktur; kayıtlar `DEMO` işaretiyle bulunur.
- Mükerrer kurulum engellenmez: modül ikinci kez kurulmaz, ama kaldırıp
  yeniden kurmak kayıtları çoğaltır.
- Pest / dezenfeksiyon / yağlı kanal eklentileri kuruluysa demo kayıtları yine
  `general` + `other` tipleriyle gelir; sektör alanları boş kalır.
