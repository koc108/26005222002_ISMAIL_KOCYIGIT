# Ders Notu ve Çalışma Kaynağı Takip API (BPR281 Final Projesi)

- **Öğrenci:** İsmail KOÇYİĞİT (26005222002)
- **GitHub Repository:** https://github.com/koc108/bpr281-ders-notlari-api

Bu API, üniversite öğrencilerinin ders çalışma kaynaklarını ve önemli notlarını düzenli bir şekilde kaydetmesini, aramasını ve güncellemesini sağlar.

## Kurulum
1. Depoyu klonlayın ve proje dizinine geçin.
2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## Çalıştırma
Uygulamayı yerel sunucuda başlatmak için:
```bash
python app.py
```
Sunucu varsayılan olarak `http://127.0.0.1:5000` adresinde çalışacaktır.

## Testleri Çalıştırma
Otomatik birim ve entegrasyon testlerini çalıştırmak için:
```bash
pytest -v
```

## Endpoint Tablosu

| Yöntem | Yol | Açıklama | Başarı Kodu | Hata Kodları |
| :--- | :--- | :--- | :--- | :--- |
| GET | `/` | API tanıtımı ve endpoint listesi | 200 | — |
| GET | `/api/notlar` | Tüm kayıtları listeler (`?q=` ile arama) | 200 | — |
| GET | `/api/notlar/<id>` | Belirtilen ID'ye sahip kaydı getirir | 200 | 404 |
| POST | `/api/notlar` | Yeni ders notu kaydı oluşturur | 201 | 400 |
| PUT | `/api/notlar/<id>` | Mevcut ders notu kaydını günceller | 200 | 400, 404 |
| DELETE | `/api/notlar/<id>` | Ders notu kaydını siler | 204 | 404 |
