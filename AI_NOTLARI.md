# Yapay Zekâ Kullanım Kaydı

## 1. Prompt Kayıtları

### Prompt 1: Plan ve Endpoint Tasarımı
- **Tarih:** 17.12.2026
- **Kullanılan Araç:** Gemini
- **Amaç:** Ders notu takip sistemi için RESTful endpoint yapısını ve HTTP durum kodlarını belirlemek.
- **Prompt Tam Metni:** "Ders Notu / Çalışma Kaynağı Takibi konusu için Python Flask REST API endpoint tasarımı, veritabanı tablo alanları ve uygun HTTP durum kodlarını önerir misin?"
- **Alınan Yanıtın Özeti:** `notlar` tablosu için `id`, `baslik`, `ders_adi`, `oncelik` ve `olusturma` alanları ile temel CRUD rotaları önerildi.
- **Karar ve Gerekçe:** **Kabul edildi.** REST standartlarına ve ödev şartnamesindeki zorunlu/isteğe bağlı alan kurallarına tam uyum sağladığı için doğrudan uygulandı.

### Prompt 2: Veritabanı Şeması ve Bağlantısı
- **Tarih:** 17.12.2026
- **Kullanılan Araç:** Gemini
- **Amaç:** SQLite bağlantısını yöneten ve hem uygulama hem test veritabanını destekleyen modülü oluşturmak.
- **Prompt Tam Metni:** "Flask uygulamasında sqlite3 kullanarak veritabanı bağlantısını yöneten ve testler sırasında farklı bir veritabanı dosyası kullanabilmemi sağlayan db.py ve schema.sql kodlarını yazar mısın?"
- **Alınan Yanıtın Özeti:** `sqlite3.Row` fabrikası kullanan ve `DB_PATH` parametresi alabilen `get_db_connection` ile `init_db` fonksiyonları üretildi.
- **Karar ve Gerekçe:** **Değiştirilerek kabul edildi.** Bağlantıların her istek sonunda sızıntı yapmadan kapanması için rota içlerine `try...finally` blokları eklendi.

### Prompt 3: Veri Doğrulama ve Hata Yönetimi
- **Tarih:** 17.12.2026
- **Kullanılan Araç:** Gemini
- **Amaç:** Eksik alanlar, karakter sınırı ve hatalı JSON formatları için 400 hata yanıtları üretmek.
- **Prompt Tam Metni:** "POST ve PUT isteklerinde gelen JSON verisini doğrulayan, baslik uzunluğunu 200 karakterle sınırlayan ve oncelik alanının 1-5 arası tam sayı olmasını kontrol eden bir doğrulama fonksiyonu ile Flask hata yakalayıcıları yazar mısın?"
- **Alınan Yanıtın Özeti:** `validate_note_payload` fonksiyonu ve `@app.errorhandler` dekoratörleri oluşturuldu.
- **Karar ve Gerekçe:** **Değiştirilerek kabul edildi.** Python'da `bool` tipi `int` alt sınıfı olduğu için `oncelik` alanına `true/false` gönderilmesini engellemek amacıyla `isinstance(oncelik, bool)` kontrolü eklendi.

### Prompt 4: Otomatik Pytest Senaryoları
- **Tarih:** 17.12.2026
- **Kullanılan Araç:** Gemini
- **Amaç:** T1-T10 test senaryolarını gerçek veritabanından izole biçimde çalıştıran pytest dosyasını yazmak.
- **Prompt Tam Metni:** "Flask API için tmp_path fixture'ı kullanarak izole SQLite veritabanında çalışan, boş liste, oluşturma, doğrulama hatası, 404, güncelleme, silme, büyük/küçük harf duyarsız arama ve bozuk JSON durumlarını test eden pytest kodları yazar mısın?"
- **Alınan Yanıtın Özeti:** `pytest` fixture yapısı ve 10 adet test fonksiyonu üretildi.
- **Karar ve Gerekçe:** **Kabul edildi.** Tüm test senaryoları gerçek veritabanına dokunmadan geçici dizinde çalıştığı için doğrudan kullanıldı.

### Prompt 5: Hata Ayıklama (Bozuk JSON Yakalama)
- **Tarih:** 17.12.2026
- **Kullanılan Araç:** Gemini
- **Amaç:** Bozuk JSON gönderildiğinde Flask'ın varsayılan HTML sayfası yerine JSON 400 döndürmesini sağlamak.
- **Prompt Tam Metni:** "Flask'ta istemci bozuk bir JSON gövdesi gönderdiğinde varsayılan HTML 400 sayfası yerine JSON formatında hata mesajı döndürmek için nasıl bir yakalayıcı eklemeliyim?"
- **Alınan Yanıtın Özeti:** `werkzeug.exceptions.BadRequest` istisnasını yakalayan `@app.errorhandler(BadRequest)` fonksiyonu önerildi.
- **Karar ve Gerekçe:** **Kabul edildi.** Ödevdeki tüm hataların JSON dönmesi kuralını garanti altına aldığı için `app.py` dosyasına eklendi.

---

## 2. Kod Açıklamaları

### Açıklama 1: Route Fonksiyonu (`app.py` - `create_note`)
```python
@app.route("/api/notlar", methods=["POST"])
def create_note():
    data = request.get_json(silent=False)
    is_valid, error_msg = validate_note_payload(data)
    if not is_valid:
        return jsonify({"hata": error_msg}), 400
```
**Açıklama:** Bu fonksiyon `/api/notlar` adresine gelen `POST` isteklerini karşılar. İlk satırda `request.get_json(silent=False)` ile gelen gövdeyi JSON olarak ayrıştırır; eğer JSON sözdizimi bozuksa Werkzeug `BadRequest` hatası fırlatır ve tanımladığımız hata yakalayıcı devreye girerek `400` döndürür. Ardından veriler `validate_note_payload` fonksiyonuna gönderilir. Veri kurallara uymuyorsa veritabanına hiç dokunulmadan hata açıklaması JSON formatında ve `400` durum koduyla istemciye iletilir. Doğrulama başarılı olursa kayıt SQLite veritabanına eklenir ve oluşturulan kaydın son hali `201 Created` koduyla döndürülür.

### Açıklama 2: Doğrulama Koşulu (`app.py` - `validate_note_payload` içindeki öncelik kontrolü)
```python
    if oncelik is not None:
        if isinstance(oncelik, bool) or not isinstance(oncelik, int) or not (1 <= oncelik <= 5):
            return False, "'oncelik' 1 ile 5 arasında bir tam sayı olmalıdır."
```
**Açıklama:** Veritabanı şemasında `oncelik` alanı isteğe bağlı tanımlandığı için önce değerin `None` olup olmadığına bakılır. Eğer kullanıcı bu alanı göndermişse üç farklı kontrol sırayla uygulanır: İlk olarak Python dilinde `True` ve `False` değerleri teknik olarak tam sayı (`int`) sayıldığı için `isinstance(oncelik, bool)` ile mantıksal değerler elenir. İkinci olarak değerin gerçekten tam sayı olup olmadığı (`not isinstance(oncelik, int)`) kontrol edilir; böylece metin veya ondalıklı sayı girişleri engellenir. Son olarak sayının `1` ile `5` aralığında olup olmadığı doğrulanır ve şartlardan biri bile sağlanmazsa `400` hatası için hata mesajı üretilir.
