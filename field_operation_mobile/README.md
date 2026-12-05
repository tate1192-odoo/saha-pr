# Field Operation Mobile

Saha mobil uygulaması (`tate1192/saha-mobile-app`) için token tabanlı JSON API.
Odoo 19 uçları `/api/mobile/v1` altında; oturum, iş kaydı ve şema güdümlü
form uçları buradan açılır. Foto/konum uçları henüz yok.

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
| GET | `/api/mobile/v1/jobs/<id>/forms` | işin formları |
| GET | `/api/mobile/v1/forms/<id>` | form şeması + değerler + satırlar |
| POST | `/api/mobile/v1/forms/<id>` | beyaz listedeki alanları ve satırları kaydet |
| POST | `/api/mobile/v1/forms/<id>/signature` | müşteri/personel imzası (base64 PNG) |
| POST | `/api/mobile/v1/forms/<id>/complete` | new → completed (imzalar tamamsa) |
| GET | `/api/mobile/v1/meta/jobs` | kullanıcının görebildiği iş alanları |
| GET | `/api/mobile/v1/meta/forms?type=<t>` | form + hizmet tipi alan şeması |
| GET | `/api/mobile/v1/meta/service-types` | kurulu form eklentileri |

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

## Çevrimdışı yazmalar: idempotency ve çakışma

İstemci kuyruktaki her yazmayı benzersiz bir `X-Client-Request-Id` ile gönderir.
Sunucu yazmayı işleyip cevap kaybolduğunda yapılan tekrar **aynı anahtarı**
taşır; `field.operation.mobile.request` tablosunda `(user_id, request_key)`
tekil olduğundan ikinci istek yazmayı tekrar çalıştırmaz, saklanan ilk `data`
cevabını döner.

- Yalnızca **başarılı POST yazma** yanıtları önbelleğe alınır; 4xx/5xx/HTML
  yanıtlar kaydedilmez (gerçekten yeniden denenmelidir).
- `@idempotent` yalnızca dört yazma ucunda (`jobs/<id>/status`, `forms/<id>`,
  `forms/<id>/signature`, `forms/<id>/complete`); okuma ve auth uçları asla
  önbelleğe alınmaz. Anahtar kullanıcıya bağlıdır: ortak cihazda bir
  personelin anahtarı başkasının cevabını döndürmez.
- Kayıtlar günlük `ir.cron` ile 30 günde bir temizlenir
  (`field.operation.mobile.request.purge()`).

İş/form yanıtlarında `write_date` (naive UTC, `YYYY-MM-DD HH:MM:SS`) döner.
İstemci bu değeri bir sonraki yazmada `X-Expected-Write-Date` başlığıyla ya da
gövdedeki `expected_write_date` alanıyla geri gönderebilir. Kayıt o arada
(ofis tarafından) değişmişse **409 `CONFLICT`** döner ve `error.details`
içinde `write_date` ile güncel kayıt (`current`) bulunur; istemci yenileyip
kullanıcıya sorabilir. Başlık/alan gönderilmezse davranış eskisi gibi sürer
(eski mobil sürümlerle uyumlu).

## Kurulum

```bash
odoo-bin -c odoo.conf -d <db> -i field_operation_mobile --stop-after-init
```

Testler:

```bash
odoo-bin -c odoo.conf -d <db> -u field_operation_mobile \
  --test-enable --test-tags=/field_operation_mobile --stop-after-init
```

## Görünürlük

Alan listesi iki katmandan geçer: modüldeki beyaz liste (hangi alan hiç
konuşulabilir) ve Odoo grubu (`fields_get` kullanıcının göremediği alanı hiç
döndürmez). Müşteri fiyatı saha personeline göstermek isterse Odoo'da o
kullanıcıya yetkiyi verir; API kodu değişmez, `sudo` ile grup atlanmaz.

Durum (`status`), referans ve iş bağlantısı genel kaydetme ucundan yazılamaz;
durum yalnızca `complete` ucuyla `new → completed` olarak ilerler. Formu kapatmak
(`done`) ve iptal ofis yetkisidir.

## Sıradaki adım

Foto/ek yükleme (`/media`), konum (`/gps/ping`) ve hizmet tipi satırlarının
(pest/disinfect/grease_duct) uçtan uca testi. İstemcinin `write_date`'i saklayıp
`X-Expected-Write-Date` göndermesi de ayrı bir mobil PR.
