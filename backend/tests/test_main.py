from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# run with `uv run pytest tests/test_main.py -v`

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "reachable"}


def test_reject_empty_file():
    response = client.post("/import/file", files={"file": ("sample.txt", b"")}) # no body inside .txt
    assert response.status_code == 422


def test_reject_empty_input():
    response = client.post("/import/text", json={"text": ""}) # no body inside json body (frontend already rejects upload button in this case)
    assert response.status_code == 422


# tests that pass through processing pipeline

# .txt file
def test_return_cleaned_txt_source():
    body = b"First sentence. Second sentence!\n\nAnd a second paragraph."
    response = client.post("/import/file", files={"file": ("sample.txt", body)})
    assert response.status_code == 200

    source = response.json()

    assert source["metadata"]["title"] == "sample" # title from file name
    assert source["metadata"]["totalSentences"] == 3
    assert [s["text"] for s in source["sentences"]] == [ # structured paragraphs/sentences
        "First sentence.",
        "Second sentence!",
        "And a second paragraph.",
    ]

# raw text input
def test_return_cleaned_text_source():
    response = client.post("/import/text", json={"text": "A text pasted without a belonging file."})
    assert response.status_code == 200

    source = response.json()
    assert source["metadata"]["title"] == "" # no title
    assert source["metadata"]["totalSentences"] == 1
    assert [s["text"] for s in source["sentences"]] == [
        "A text pasted without a belonging file."
    ]

# .epub file

# .pdf file

# URL