from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# run with pytest

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "reachable"}

# simple test that imported file was received (no processing yet)
def test_import_file_receives_upload():
    response = client.post("/import/file", files={"file": ("sample.txt", b"Sample body.")})
    assert response.status_code == 501

# simple test that pasted text was received (the same text is returned)
def test_import_text_returns_text():
    response = client.post("/import/text", json={"text": "Unprocessed sample text."})
    assert response.status_code == 200
    assert response.json() == {"text": "Unprocessed sample text."}