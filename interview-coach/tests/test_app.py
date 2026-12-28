import io

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app import delivery, documents, llm, server, store


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "t.db")
    monkeypatch.setattr(llm, "ask", lambda prompt, max_tokens=300: "Why actuarial work?")
    server.state.update(cv="", job="", question="", feedback="", asked=[])
    return TestClient(server.app, base_url="http://127.0.0.1")


def test_practice_round_is_saved(client):
    assert client.post("/context", json={"cv": "Python", "job": "Analyst"}).status_code == 200
    assert client.post("/question").json()["question"] == "Why actuarial work?"
    r = client.post("/feedback", json={"answer": "Um, I cut costs 10%", "seconds": 30})
    assert r.json()["delivery"]["fillers"] == {"um": 1}
    assert len(client.get("/history").json()) == 1
    client.delete("/history")
    assert client.get("/history").json() == []


def test_feedback_needs_question(client):
    assert client.post("/feedback", json={"answer": "hi"}).status_code == 400


def test_model_down_gives_503(client, monkeypatch):
    def fail(*a, **k):
        raise llm.ModelUnavailable("off")
    monkeypatch.setattr(llm, "ask", fail)
    assert client.post("/question").status_code == 503


def test_other_websites_blocked(client):
    r = client.post("/question", headers={"origin": "https://example.com"})
    assert r.status_code == 403
    assert client.get("/state", headers={"host": "example.com"}).status_code == 400


def test_own_origin_allowed(client):
    assert client.post("/question", headers={"origin": "http://127.0.0.1"}).status_code == 200


def test_docx_and_bad_file(client):
    doc, buf = Document(), io.BytesIO()
    doc.add_paragraph("Excel and SQL")
    doc.save(buf)
    r = client.post("/document", files={"file": ("cv.docx", buf.getvalue())})
    assert "Excel and SQL" in r.json()["text"]
    assert client.post("/document", files={"file": ("cv.exe", b"x")}).status_code == 400


def test_relevant_picks_matching_block():
    text = ("Volunteer librarian. " * 25) + "\n" + ("Built Python reserving model. " * 12)
    assert "reserving" in documents.relevant(text, "Python modelling?", limit=450)


def test_words_per_minute():
    assert delivery.measure("one two three", 60)["words_per_minute"] == 3
