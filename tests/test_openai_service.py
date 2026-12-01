import sys
from types import SimpleNamespace

import pytest
from pydantic import SecretStr

from backend.app.config import settings
from backend.app.services.openai_service import OpenAIUnavailableError, analyze_document_with_openai, explain_with_openai, is_openai_configured


def test_openai_is_optional_when_key_is_missing(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", None)
    assert not is_openai_configured()
    with pytest.raises(OpenAIUnavailableError):
        explain_with_openai("explain", "grounded context", "question")


def test_openai_request_uses_configured_model_and_disables_storage(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", SecretStr("test-key"))
    seen = {}

    class FakeClient:
        def __init__(self, **kwargs):
            seen["client"] = kwargs
            self.responses = self

        def create(self, **kwargs):
            seen["request"] = kwargs
            return SimpleNamespace(output_text="A grounded explanation.")

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeClient))
    answer = explain_with_openai("explain", "verified context", "user question")

    assert answer == "A grounded explanation."
    assert seen["request"]["store"] is False
    assert seen["request"]["model"] == settings.openai_model
    assert "verified context" in seen["request"]["input"][1]["content"]


def test_document_summary_sends_pdf_to_responses_without_storing(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", SecretStr("test-key"))
    seen = {}

    class FakeClient:
        def __init__(self, **kwargs):
            self.responses = self

        def create(self, **kwargs):
            seen.update(kwargs)
            return SimpleNamespace(output_text="Summary from document")

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeClient))
    result = analyze_document_with_openai("notice.pdf", "application/pdf", b"sample pdf")

    assert result == "Summary from document"
    assert seen["store"] is False
    content = seen["input"][1]["content"]
    assert any(item["type"] == "input_file" and item["filename"] == "notice.pdf" for item in content)


def test_document_question_includes_image_and_question(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", SecretStr("test-key"))
    seen = {}

    class FakeClient:
        def __init__(self, **kwargs):
            self.responses = self

        def create(self, **kwargs):
            seen.update(kwargs)
            return SimpleNamespace(output_text="Answer from image")

    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeClient))
    result = analyze_document_with_openai("notice.png", "image/png", b"sample image", "What date is shown?")

    assert result == "Answer from image"
    content = seen["input"][1]["content"]
    assert any(item["type"] == "input_image" and item["image_url"].startswith("data:image/png;base64,") for item in content)
    assert "What date is shown?" in content[0]["text"]
