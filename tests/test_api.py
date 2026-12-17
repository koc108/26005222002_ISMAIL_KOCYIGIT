import pytest
from app import app
from db import init_db

@pytest.fixture
def client(tmp_path):
    test_db = str(tmp_path / "test_ders_notlari.db")
    app.config["TESTING"] = True
    app.config["DB_PATH"] = test_db
    init_db(test_db)
    with app.test_client() as client:
        yield client

def test_t1_empty_list(client):
    res = client.get("/api/notlar")
    assert res.status_code == 200
    assert res.get_json() == []

def test_t2_create_valid_note(client):
    payload = {"baslik": "REST API Temelleri", "ders_adi": "BPR281", "oncelik": 5}
    res = client.post("/api/notlar", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert data["id"] == 1
    assert data["baslik"] == "REST API Temelleri"
    assert data["ders_adi"] == "BPR281"
    assert data["oncelik"] == 5

def test_t3_missing_baslik_returns_400(client):
    payload = {"ders_adi": "BPR281", "oncelik": 3}
    res = client.post("/api/notlar", json=payload)
    assert res.status_code == 400
    assert "hata" in res.get_json()

def test_t4_get_nonexistent_id_returns_404(client):
    res = client.get("/api/notlar/9999")
    assert res.status_code == 404
    assert "hata" in res.get_json()

def test_t5_update_note_and_verify(client):
    client.post("/api/notlar", json={"baslik": "SQL Giriş", "ders_adi": "Veritabanı", "oncelik": 2})
    update_res = client.put("/api/notlar/1", json={"baslik": "SQL İleri", "ders_adi": "Veritabanı I", "oncelik": 4})
    assert update_res.status_code == 200
    get_res = client.get("/api/notlar/1")
    assert get_res.get_json()["ders_adi"] == "Veritabanı I"

def test_t6_delete_note_and_verify_404(client):
    client.post("/api/notlar", json={"baslik": "Silinecek Not", "ders_adi": "Test"})
    del_res = client.delete("/api/notlar/1")
    assert del_res.status_code == 204
    get_res = client.get("/api/notlar/1")
    assert get_res.status_code == 404

def test_t7_search_case_insensitive(client):
    client.post("/api/notlar", json={"baslik": "Python Döngüler Özeti", "ders_adi": "BPR281"})
    client.post("/api/notlar", json={"baslik": "HTML Etiketleri", "ders_adi": "Web"})
    res = client.get("/api/notlar?q=dÖnGü")
    data = res.get_json()
    assert res.status_code == 200
    assert len(data) == 1
    assert data[0]["baslik"] == "Python Döngüler Özeti"

def test_t8_persistence_across_app_instances(tmp_path):
    db_file = str(tmp_path / "persist.db")
    init_db(db_file)
    app.config["DB_PATH"] = db_file

    with app.test_client() as client1:
        client1.post("/api/notlar", json={"baslik": "Kalıcı Not", "ders_adi": "BPR281"})

    with app.test_client() as client2:
        res = client2.get("/api/notlar")
        data = res.get_json()
        assert len(data) == 1
        assert data[0]["baslik"] == "Kalıcı Not"

def test_t9_malformed_json_returns_400(client):
    res = client.post("/api/notlar", data="{bozuk_json:", content_type="application/json")
    assert res.status_code == 400
    assert "hata" in res.get_json()

def test_t10_root_endpoint(client):
    res = client.get("/")
    assert res.status_code == 200
    data = res.get_json()
    assert "api_adi" in data
    assert "endpoints" in data
