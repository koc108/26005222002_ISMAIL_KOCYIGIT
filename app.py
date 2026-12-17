from flask import Flask, request, jsonify
from werkzeug.exceptions import BadRequest
from db import get_db_connection, init_db

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

def validate_note_payload(data):
    if not isinstance(data, dict):
        return False, "Geçersiz JSON gövdesi."
    
    baslik = data.get("baslik")
    ders_adi = data.get("ders_adi")
    oncelik = data.get("oncelik")

    if not baslik or not isinstance(baslik, str) or not baslik.strip():
        return False, "'baslik' alanı zorunludur ve boş olamaz."
    if len(baslik.strip()) > 200:
        return False, "'baslik' en fazla 200 karakter olabilir."

    if not ders_adi or not isinstance(ders_adi, str) or not ders_adi.strip():
        return False, "'ders_adi' alanı zorunludur ve boş olamaz."

    if oncelik is not None:
        if isinstance(oncelik, bool) or not isinstance(oncelik, int) or not (1 <= oncelik <= 5):
            return False, "'oncelik' 1 ile 5 arasında bir tam sayı olmalıdır."

    return True, None

@app.errorhandler(BadRequest)
def handle_bad_request(e):
    return jsonify({"hata": "Bozuk veya geçersiz JSON formatı."}), 400

@app.errorhandler(404)
def handle_not_found(e):
    return jsonify({"hata": "İstenen kaynak bulunamadı."}), 404

@app.errorhandler(500)
def handle_internal_error(e):
    return jsonify({"hata": "Sunucu içi beklenmeyen bir hata oluştu."}), 500

@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "api_adi": "Ders Notu ve Çalışma Kaynağı Takip API",
        "aciklama": "Üniversite öğrencilerinin ders çalışma kaynaklarını ve önemli notlarını düzenli bir şekilde kaydetmesini, aramasını ve güncellemesini sağlar.",
        "endpoints": [
            {"yontem": "GET", "yol": "/", "aciklama": "API tanıtımı ve endpoint listesi"},
            {"yontem": "GET", "yol": "/api/notlar", "aciklama": "Tüm notları listeler (?q= ile başlıkta arama)"},
            {"yontem": "GET", "yol": "/api/notlar/<id>", "aciklama": "Belirtilen ID'ye sahip tek notu getirir"},
            {"yontem": "POST", "yol": "/api/notlar", "aciklama": "Yeni bir ders notu oluşturur"},
            {"yontem": "PUT", "yol": "/api/notlar/<id>", "aciklama": "Mevcut bir ders notunu günceller"},
            {"yontem": "DELETE", "yol": "/api/notlar/<id>", "aciklama": "Belirtilen ders notunu siler"}
        ]
    }), 200

@app.route("/api/notlar", methods=["GET"])
def get_notes():
    q = request.args.get("q", "").strip()
    conn = get_db_connection(app.config.get("DB_PATH"))
    try:
        if q:
            rows = conn.execute(
                "SELECT * FROM notlar WHERE LOWER(baslik) LIKE LOWER(?) ORDER BY id ASC",
                (f"%{q}%",)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM notlar ORDER BY id ASC").fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        conn.close()

@app.route("/api/notlar/<int:note_id>", methods=["GET"])
def get_note(note_id):
    conn = get_db_connection(app.config.get("DB_PATH"))
    try:
        row = conn.execute("SELECT * FROM notlar WHERE id = ?", (note_id,)).fetchone()
        if row is None:
            return jsonify({"hata": "Ders notu bulunamadı."}), 404
        return jsonify(dict(row)), 200
    finally:
        conn.close()

@app.route("/api/notlar", methods=["POST"])
def create_note():
    data = request.get_json(silent=False)
    is_valid, error_msg = validate_note_payload(data)
    if not is_valid:
        return jsonify({"hata": error_msg}), 400

    baslik = data["baslik"].strip()
    ders_adi = data["ders_adi"].strip()
    oncelik = data.get("oncelik")

    conn = get_db_connection(app.config.get("DB_PATH"))
    try:
        cursor = conn.execute(
            "INSERT INTO notlar (baslik, ders_adi, oncelik) VALUES (?, ?, ?)",
            (baslik, ders_adi, oncelik)
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM notlar WHERE id = ?", (new_id,)).fetchone()
        return jsonify(dict(row)), 201
    finally:
        conn.close()

@app.route("/api/notlar/<int:note_id>", methods=["PUT"])
def update_note(note_id):
    data = request.get_json(silent=False)
    is_valid, error_msg = validate_note_payload(data)
    if not is_valid:
        return jsonify({"hata": error_msg}), 400

    conn = get_db_connection(app.config.get("DB_PATH"))
    try:
        existing = conn.execute("SELECT * FROM notlar WHERE id = ?", (note_id,)).fetchone()
        if existing is None:
            return jsonify({"hata": "Güncellenecek ders notu bulunamadı."}), 404

        baslik = data["baslik"].strip()
        ders_adi = data["ders_adi"].strip()
        oncelik = data.get("oncelik")

        conn.execute(
            "UPDATE notlar SET baslik = ?, ders_adi = ?, oncelik = ? WHERE id = ?",
            (baslik, ders_adi, oncelik, note_id)
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM notlar WHERE id = ?", (note_id,)).fetchone()
        return jsonify(dict(updated)), 200
    finally:
        conn.close()

@app.route("/api/notlar/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    conn = get_db_connection(app.config.get("DB_PATH"))
    try:
        existing = conn.execute("SELECT * FROM notlar WHERE id = ?", (note_id,)).fetchone()
        if existing is None:
            return jsonify({"hata": "Silinecek ders notu bulunamadı."}), 404

        conn.execute("DELETE FROM notlar WHERE id = ?", (note_id,))
        conn.commit()
        return "", 204
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
