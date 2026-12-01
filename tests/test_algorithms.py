import pymupdf

from backend.app.algorithms.document_classifier import classify_document
from backend.app.algorithms.eligibility_engine import evaluate
from backend.app.algorithms.readiness_calculator import readiness
from backend.app.services.document_service import extract_document


def test_eligibility_marks_missing_answers_unknown():
    conditions = [{"field": "student", "label": "Is a student", "operator": "equals", "value": True, "explanation": "Sample condition"}]
    result = evaluate(conditions, {})
    assert result["result"] == "INCOMPLETE_INFORMATION"
    assert result["criteria"][0]["result"] == "UNKNOWN"


def test_eligibility_reports_failed_rule_without_guaranteeing_approval():
    conditions = [{"field": "student", "label": "Is a student", "operator": "equals", "value": True, "explanation": "Sample condition"}]
    result = evaluate(conditions, {"student": False})
    assert result["result"] == "NOT_ELIGIBLE_BASED_ON_AVAILABLE_INFORMATION"
    assert "does not guarantee approval" in result["notice"]


def test_rule_classifier_uses_keywords_and_has_other_fallback():
    assert classify_document("Income Certificate, annual income") == "Income certificate"
    assert classify_document("unrelated words") == "Other"


def test_rule_classifier_recognizes_general_government_documents():
    assert classify_document("Government circular no 21: scheme guidelines") == "Scheme guidelines / circular"
    assert classify_document("Application form: applicant signature") == "Application form"
    assert classify_document("Government order issued by the department") == "Government letter / notice"


def test_readiness_weights_are_transparent_and_configured():
    assert readiness(2, 1, 1, 2, 1, 1, 2) == 60


def test_pdf_text_extraction_reads_searchable_text():
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Educational certificate")
    content = document.tobytes()
    document.close()
    text, status = extract_document("sample.pdf", content)
    assert "Educational certificate" in text
    assert "complete" in status
