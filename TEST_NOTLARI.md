# Test Raporu ve Senaryo Sonuçları

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Durum |
| :--- | :--- | :--- | :--- | :--- |
| T1 | Veri yokken `GET /api/notlar` | 200 ve boş dizi `[]` | 200 OK ve `[]` döndü | GEÇTİ |
| T2 | Geçerli veri ile `POST /api/notlar` | 201; yanıtta id ve kayıt bilgisi | 201 Created ve tam JSON nesnesi döndü | GEÇTİ |
| T3 | POST'ta `baslik` alanını çıkarma | 400 ve JSON hata mesajı | 400 Bad Request ve `{"hata": ...}` döndü | GEÇTİ |
| T4 | `GET /api/notlar/9999` | 404 Not Found | 404 Not Found ve JSON hata döndü | GEÇTİ |
| T5 | PUT ile `ders_adi` değiştirme + GET | 200; değişiklik GET yanıtında görünür | 200 OK ve güncel veri doğrulandı | GEÇTİ |
| T6 | DELETE sonrası aynı ID ile GET | DELETE 204; sonraki GET 404 | DELETE 204 No Content, GET 404 döndü | GEÇTİ |
| T7 | `?q=dÖnGü` ile büyük/küçük harf karışık arama | Yalnızca eşleşen kayıtlar döner | Sadece ilgili kayıt filtrelenerek döndü | GEÇTİ |
| T8 | Sunucu yeniden başlatma sonrası GET | Önceki kayıtlar korunur | SQLite dosyasından veriler eksiksiz okundu | GEÇTİ |
| T9 | Bozuk JSON gövdesiyle POST | 400 Bad Request | `BadRequest` yakalandı ve 400 JSON döndü | GEÇTİ |
| T10 | `GET /` ana dizin isteği | 200; API adı ve endpoint listesi | 200 OK ve endpoint listesi JSON olarak döndü | GEÇTİ |
