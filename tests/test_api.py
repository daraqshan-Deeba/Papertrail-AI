from fastapi.testclient import TestClient

from backend.app import config
from backend.app.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_scheme_catalog_is_seeded_and_demo_is_labeled():
    with TestClient(app) as client:
        response = client.get("/api/v1/schemes")
    assert response.status_code == 200
    assert response.json()
    assert response.json()[0]["verification_status"] == "demonstration"


def test_unknown_scheme_returns_404():
    with TestClient(app) as client:
        response = client.get("/api/v1/schemes/not-a-scheme")
    assert response.status_code == 404


def test_unsupported_document_type_is_rejected():
    with TestClient(app) as client:
        response = client.post("/api/v1/documents/upload", files={"file": ("script.exe", b"not executable", "application/octet-stream")})
    assert response.status_code == 415


def test_checklist_generation_and_completion_are_persisted():
    with TestClient(app) as client:
        scheme = client.get("/api/v1/schemes").json()[0]
        response = client.post("/api/v1/checklist/generate", json={"scheme_id": scheme["id"], "answers": {}, "document_ids": []})
        assert response.status_code == 200
        checklist = response.json()
        assert checklist["items"]
        item_id = checklist["items"][0]["id"]
        updated = client.patch(f"/api/v1/checklist/{checklist['id']}/items/{item_id}", json={"completed": True})
        assert updated.status_code == 200
        persisted = client.get(f"/api/v1/checklist/{checklist['id']}")
    assert persisted.json()["items"][0]["done"] is True


def test_guideline_explanation_requires_explicit_consent():
    with TestClient(app) as client:
        response = client.post("/api/v1/assistant/explain-guideline", json={"text": "Applicants must provide an authenticated income certificate.", "consent": False})
    assert response.status_code == 400


def test_guideline_explanation_without_api_key_returns_clear_error(monkeypatch):
    monkeypatch.setattr(config.settings, "openai_api_key", None)
    with TestClient(app) as client:
        response = client.post("/api/v1/assistant/explain-guideline", json={"text": "Applicants must provide an authenticated income certificate.", "consent": True})
    assert response.status_code == 503


def test_personalized_guidance_requires_consent():
    with TestClient(app) as client:
        response = client.post("/api/v1/assistant/personalized-guidance", json={"checklist_id": 1, "consent": False})
    assert response.status_code == 400


def test_document_explanation_requires_explicit_consent():
    with TestClient(app) as client:
        response = client.post("/api/v1/documents/999/explain", json={"consent": False})
    assert response.status_code == 400


def test_document_question_requires_explicit_consent():
    with TestClient(app) as client:
        response = client.post("/api/v1/documents/999/ask", json={"question": "What is this document for?", "consent": False})
    assert response.status_code == 400


def test_document_summary_is_available_without_an_ai_request():
    with TestClient(app) as client:
        response = client.get("/api/v1/documents/999/summary")
    assert response.status_code == 404
