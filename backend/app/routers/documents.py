import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.algorithms.document_classifier import classify_document
from backend.app.config import settings
from backend.app.dependencies import get_db
from backend.app.models import Document, DocumentSummary
from backend.app.schemas import CategoryUpdate, DocumentExplainRequest, DocumentQuestionRequest
from backend.app.services.document_service import extract_document
from backend.app.services.openai_service import OpenAIUnavailableError, analyze_document_with_openai, is_openai_configured

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])
ALLOWED = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
CATEGORIES = {"Aadhaar card", "PAN card", "Income certificate", "Caste certificate", "Residence certificate", "Birth certificate", "Educational certificate", "Bank passbook", "Government letter / notice", "Scheme guidelines / circular", "Application form", "Other government document", "Other"}


@router.post("/upload", status_code=201)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    original_name = Path(file.filename or "upload").name
    suffix = Path(original_name).suffix.lower()
    if suffix not in ALLOWED or file.content_type != ALLOWED[suffix]:
        raise HTTPException(status_code=415, detail="Upload a PDF, JPG, JPEG, or PNG file with a matching content type.")
    max_bytes = settings.max_upload_mb * 1024 * 1024
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File is larger than the {settings.max_upload_mb} MB limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    try:
        text, status = extract_document(original_name, content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    category = classify_document(text)
    stored_name = f"{uuid.uuid4().hex}{suffix}"
    directory = Path(settings.upload_dir).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    (directory / stored_name).write_bytes(content)
    document = Document(file_name=original_name[:255], stored_name=stored_name, content_type=ALLOWED[suffix], size_bytes=len(content), category=category, extracted_text=text[:100_000], processing_status=status)
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@router.get("")
def list_documents(db: Session = Depends(get_db)):
    return db.scalars(select(Document).order_by(Document.created_at.desc())).all()


def _selected_document(document_id: int, db: Session) -> tuple[Document, Path, bytes]:
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    directory = Path(settings.upload_dir).resolve()
    path = (directory / document.stored_name).resolve()
    if path.parent != directory or not path.is_file():
        raise HTTPException(status_code=404, detail="The stored document file is unavailable")
    return document, path, path.read_bytes()


@router.get("/{document_id}/summary")
def get_document_summary(document_id: int, db: Session = Depends(get_db)):
    if not db.get(Document, document_id):
        raise HTTPException(status_code=404, detail="Document not found")
    summary = db.scalar(select(DocumentSummary).where(DocumentSummary.document_id == document_id))
    return {"summary": summary.result if summary else None, "openai_configured": is_openai_configured()}


@router.post("/{document_id}/explain")
def explain_document(document_id: int, payload: DocumentExplainRequest, db: Session = Depends(get_db)):
    if not payload.consent:
        raise HTTPException(status_code=400, detail="Consent is required before this document is sent to OpenAI.")
    if not is_openai_configured():
        raise HTTPException(status_code=503, detail="OpenAI is not configured. Add the key to the backend .env file.")
    document, _, content = _selected_document(document_id, db)
    try:
        result = analyze_document_with_openai(document.file_name, document.content_type, content)
    except OpenAIUnavailableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    saved = db.scalar(select(DocumentSummary).where(DocumentSummary.document_id == document_id))
    result_record = {"text": result, "ai_used": True, "notice": "AI generated from the selected document. Check important dates and requirements against the original."}
    if saved:
        saved.result = result_record
    else:
        db.add(DocumentSummary(document_id=document_id, result=result_record))
    db.commit()
    return {"summary": result_record, "openai_configured": True}


@router.post("/{document_id}/ask")
def ask_about_document(document_id: int, payload: DocumentQuestionRequest, db: Session = Depends(get_db)):
    if not payload.consent:
        raise HTTPException(status_code=400, detail="Consent is required before this document and question are sent to OpenAI.")
    if not is_openai_configured():
        raise HTTPException(status_code=503, detail="OpenAI is not configured. Add the key to the backend .env file.")
    document, _, content = _selected_document(document_id, db)
    try:
        answer = analyze_document_with_openai(document.file_name, document.content_type, content, payload.question)
    except OpenAIUnavailableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"answer": answer, "ai_used": True, "notice": "Answer grounded in the selected document; verify it against the original."}


@router.patch("/{document_id}")
def update_category(document_id: int, payload: CategoryUpdate, db: Session = Depends(get_db)):
    if payload.category not in CATEGORIES:
        raise HTTPException(status_code=422, detail="Choose one of the supported document categories.")
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    document.category = payload.category
    db.commit()
    db.refresh(document)
    return document


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    path = Path(settings.upload_dir).resolve() / document.stored_name
    if path.exists():
        path.unlink()
    summary = db.scalar(select(DocumentSummary).where(DocumentSummary.document_id == document_id))
    if summary:
        db.delete(summary)
    db.delete(document)
    db.commit()
