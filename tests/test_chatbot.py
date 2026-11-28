"""Tests automatiques (lancés en mode démo : pas besoin de clé API)."""
import os

os.environ["GEMINI_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.llm import DemoProvider  # noqa: E402
from app.main import app  # noqa: E402
from app.rag import RagEngine, chunk_text, load_documents  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_documents_are_loaded():
    docs = load_documents()
    assert len(docs) >= 6


def test_chunks_are_not_too_big():
    long_text = "\n\n".join(["Paragraphe de test assez long. " * 10] * 20)
    chunks = chunk_text(long_text, size=900)
    assert len(chunks) > 1
    assert all(len(c) <= 1300 for c in chunks)


@pytest.mark.parametrize("question,expected", [
    ("Combien coûte le pass roaming Europe ?", "05_roaming_international.md"),
    ("J'ai perdu ma carte SIM", "06_sim_esim_portabilite.md"),
    ("Comment payer ma facture ?", "04_facturation_paiement.md"),
])
def test_search_finds_right_document(question, expected):
    engine = RagEngine(DemoProvider())
    results = engine.search(question)
    assert results and results[0]["source"] == expected


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_chat_returns_answer_and_sources(client):
    r = client.post("/api/chat", json={"question": "Comment activer le roaming ?"})
    assert r.status_code == 200
    data = r.json()
    assert data["answer"]
    assert data["sources"][0]["document"] == "05_roaming_international.md"


def test_chat_rejects_empty_question(client):
    assert client.post("/api/chat", json={"question": ""}).status_code == 422


def test_homepage(client):
    r = client.get("/")
    assert r.status_code == 200 and "Assistant NovaTel" in r.text
