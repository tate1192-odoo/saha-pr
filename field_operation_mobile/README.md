# Field Operation Mobile

Saha mobil uygulaması (`tate1192/saha-mobile-app`) için token tabanlı JSON API.
Odoo 19 uçları `/api/mobile/v1` altında; iş kaydı, oturum ve (sonraki adımda)
form/foto uçları buradan açılır.

## Uçlar

| Metot | Yol | Ne yapar |
|---|---|---|
| POST | `/api/mobile/v1/auth/login` | `login`, `password`, `device_name` → access + refresh token |
| POST | `/api/mobile/v1/auth/refresh` | refresh token'ı yenisiyle değiştirir (rotation) |
| POST | `/api/mobile/v1/auth/logout` | sunulan token'ları iptal eder |
| GET | `/api/mobile/v1/me` | kullanıcı + bağlı personel kaydı |
| GET | `/api/mobile/v1/jobs` | atanmış işler; `page`, `page_size`, `status` |
| GET | `/api/mobile/v1/jobs/<id>` | iş detayı |
| POST | `/api/mobile/v1/jobs/<id>/status` | `progress` veya `done` |

Kimlik doğrulama: `Authorization: Bearer <access_token>`.

## Güvenlik kararları

- Token'lar veritabanında yalnızca SHA-256 özetiyle durur; ham değer sadece login
  yanıtında bir kez çıkar. DB yedeği sızsa bile oturum açılamaz.
- Access token 12 saat, refresh token 30 gün; refresh her kullanımda döner.
- Login denemeleri (login + IP başına 15 dakikada 10 hata) kilitlenir; kayıtlar
  bir gün sonra temizlenir.
- CORS varsayılan kapalı. Web istemcisi için
  `field_operation_mobile.cors_origins` sistem parametresine virgülle ayrılmış
  origin listesi yazılır.
- Kayıt kuralları delinmez: istek kullanıcının env'ine geçirilir
  (`request.update_env(user=user)`), böylece saha personeli yalnızca kendi
  işlerini okur/yazar. API'nin kendi domain filtresi bunu daraltır, genişletmez.

## Kurulum

```bash
odoo-bin -c odoo.conf -d <db> -i field_operation_mobile --stop-after-init
```

Testler:

```bash
odoo-bin -c odoo.conf -d <db> -u field_operation_mobile \
  --test-enable --test-tags=/field_operation_mobile --stop-after-init
```

## Sıradaki adım

Form şeması (`GET /forms/<model>/schema`), form gönderimi (`POST /forms`),
foto/ek yükleme ve çevrimdışı kuyruk için idempotency anahtarı.
