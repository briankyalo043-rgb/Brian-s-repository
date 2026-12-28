import io
from concurrent.futures import ThreadPoolExecutor

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app import config, delivery, documents, limits, llm, rubric, server, speech, store

REPLY = "Situation: 1\nTask: 2\nAction: 2\nResult: 0\nAdd the outcome."


@pytest.fixture(autouse=True)
def fresh(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "t.db")
    monkeypatch.setattr(llm, "ask", lambda prompt, max_tokens=300:
                        REPLY if "score each part" in prompt else "Why actuarial work?")
    server._states.clear()
    limits.reset()
    if store.URL:  # shared PostgreSQL database: start clean
        store.init()
        for table in ("users", "sessions", "practice"):
            store._run(f"DELETE FROM {table}")


def local():
    return TestClient(server.app, base_url="http://127.0.0.1")


def signed_in(name):
    client = local()
    store.add_user(name, "long-password-1")
    r = client.post("/login", json={"name": name, "password": "long-password-1"})
    assert r.status_code == 200
    return client


def practise(client, answer):
    client.post("/question")
    return client.post("/feedback", json={"answer": answer, "seconds": 30})


def test_local_round_scores_and_follow_up():
    client = local()
    assert client.post("/followup").status_code == 400
    r = practise(client, "Um, I cut costs 10%").json()
    assert r["scores"] == {"Situation": 1, "Task": 2, "Action": 2, "Result": 0}
    assert r["delivery"]["fillers"] == {"um": 1}
    assert client.post("/followup").json()["question"]
    assert len(client.get("/history").json()) == 1
    client.delete("/history")
    assert client.get("/history").json() == []


def test_hosted_needs_login(monkeypatch):
    monkeypatch.setattr(config, "HOSTED", True)
    client = local()
    for path in ("/state", "/history"):
        assert client.get(path).status_code == 401
    assert client.post("/question").status_code == 401
    store.add_user("amy", "long-password-1")
    assert client.post("/login", json={"name": "amy", "password": "wrong"}).status_code == 401


def test_users_cannot_see_each_other(monkeypatch):
    monkeypatch.setattr(config, "HOSTED", True)
    monkeypatch.setattr(config, "HOST", "127.0.0.1")
    # cookies are marked Secure when hosted, so talk HTTPS
    def client_for(name):
        store.add_user(name, "long-password-1")
        c = TestClient(server.app, base_url="https://127.0.0.1")
        assert c.post("/login", json={"name": name, "password": "long-password-1"}).status_code == 200
        return c
    clients = {n: client_for(n) for n in ("amy", "ben", "cat", "dan")}
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda n: practise(clients[n], f"answer from {n}"), clients))
    for name, client in clients.items():
        assert [h["answer"] for h in client.get("/history").json()] == [f"answer from {name}"]
    clients["amy"].delete("/history")
    assert len(clients["ben"].get("/history").json()) == 1


def test_logout_ends_session(monkeypatch):
    client = signed_in("amy")
    token = client.cookies[server.COOKIE]
    assert store.user_for(token) == "amy"
    monkeypatch.setattr(config, "HOSTED", True)
    store.logout(token)
    assert client.get("/state").status_code == 401


def test_old_answers_are_purged(monkeypatch):
    client = local()
    practise(client, "hello")
    monkeypatch.setattr(config, "RETENTION_DAYS", -1)
    assert client.get("/history").json() == []


def test_rate_limit():
    client = local()
    codes = [client.post("/question").status_code for _ in range(11)]
    assert codes[-1] == 429 and set(codes[:-1]) == {200}


def test_model_down(monkeypatch):
    def fail(*a, **k):
        raise llm.ModelUnavailable("off")
    monkeypatch.setattr(llm, "ask", fail)
    assert local().post("/question").status_code == 503


def test_other_websites_blocked():
    client = local()
    r = client.post("/question", headers={"origin": "https://example.com"})
    assert r.status_code == 403
    assert client.get("/state", headers={"host": "example.com"}).status_code == 400
    r = client.post("/question", headers={"origin": "http://127.0.0.1"})
    assert r.status_code == 200


def test_audio_upload(monkeypatch):
    client = local()
    files = {"file": ("a.webm", b"audio")}
    monkeypatch.setattr(speech, "transcribe", lambda data: ("hello", 2.0))
    assert client.post("/transcribe", files=files).json()["text"] == "hello"

    def bad(data):
        raise RuntimeError("corrupt")
    monkeypatch.setattr(speech, "transcribe", bad)
    assert client.post("/transcribe", files=files).status_code == 400
    monkeypatch.setattr(config, "MAX_UPLOAD", 3)
    assert client.post("/transcribe", files=files).status_code == 413


def test_documents():
    client = local()
    doc, buf = Document(), io.BytesIO()
    doc.add_paragraph("Excel and SQL")
    doc.save(buf)
    r = client.post("/document", files={"file": ("cv.docx", buf.getvalue())})
    assert "Excel and SQL" in r.json()["text"]
    for name in ("cv.exe", "cv.pdf", "cv.docx"):
        assert client.post("/document", files={"file": (name, b"junk")}).status_code == 400


def test_helpers():
    text = ("Volunteer librarian. " * 25) + "\n" + ("Built Python reserving model. " * 12)
    assert "reserving" in documents.relevant(text, "Python modelling?", limit=450)
    assert delivery.measure("one two three", 60)["words_per_minute"] == 3
    assert rubric.parse("no scores here") == {}
    with pytest.raises(ValueError):
        store.add_user("x", "short")
