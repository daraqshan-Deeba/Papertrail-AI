from copy import deepcopy

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.algorithms.readiness_calculator import readiness
from backend.app.dependencies import get_db
from backend.app.models import Checklist, Document, Scheme
from backend.app.schemas import ChecklistRequest, ChecklistUpdate

router = APIRouter(prefix="/api/v1/checklist", tags=["checklist"])


def build_items(scheme: Scheme, documents: list[Document], answers: dict, saved: list | None = None) -> list[dict]:
    old = {item["id"]: item for item in (saved or [])}
    categories = {document.category for document in documents}
    aliases = {"Identity document": {"Aadhaar card", "PAN card"}}
    items = []
    for index, required in enumerate(scheme.required_documents):
        item_id = f"document-{index}"
        available = required in categories or bool(aliases.get(required, set()) & categories)
        manual_done = old.get(item_id, {}).get("manual_done", False)
        items.append({"id": item_id, "label": required, "kind": "document", "done": available or manual_done, "manual_done": manual_done, "available": available})
    for index, criterion in enumerate(scheme.eligibility):
        item_id = f"information-{index}"
        provided = answers.get(criterion["field"]) not in (None, "")
        manual_done = old.get(item_id, {}).get("manual_done", False)
        items.append({"id": item_id, "label": f"Provide information: {criterion['label']}", "kind": "information", "done": provided or manual_done, "manual_done": manual_done, "available": False})
    return items


def pack_checklist(row: Checklist, scheme: Scheme, documents: list[Document]) -> dict:
    items = row.items
    docs = [item for item in items if item["kind"] == "document"]
    info = [item for item in items if item["kind"] == "information"]
    valid_documents = sum(1 for item in docs if item["available"])
    score = readiness(len(docs), sum(item["done"] for item in docs), sum(item["done"] for item in info), len(info), valid_documents, sum(item["done"] for item in items), len(items))
    return {"id": row.id, "scheme_id": scheme.id, "scheme_name": scheme.name, "items": items, "score": score, "score_explanation": "Documents 40%, required information 30%, recognized document categories 20%, checklist tasks 10%. This measures preparation only, not approval likelihood."}


@router.post("/generate")
def generate(payload: ChecklistRequest, db: Session = Depends(get_db)):
    scheme = db.get(Scheme, payload.scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    documents = db.scalars(select(Document)).all()
    row = Checklist(scheme_id=scheme.id, items=build_items(scheme, documents, payload.answers))
    db.add(row)
    db.commit()
    db.refresh(row)
    return pack_checklist(row, scheme, documents)


@router.get("/{checklist_id}")
def get_checklist(checklist_id: int, db: Session = Depends(get_db)):
    row = db.get(Checklist, checklist_id)
    if not row:
        raise HTTPException(status_code=404, detail="Checklist not found")
    scheme = db.get(Scheme, row.scheme_id)
    documents = db.scalars(select(Document)).all()
    row.items = build_items(scheme, documents, {}, row.items)
    db.commit()
    return pack_checklist(row, scheme, documents)


@router.patch("/{checklist_id}/items/{item_id}")
def update_item(checklist_id: int, item_id: str, payload: ChecklistUpdate, db: Session = Depends(get_db)):
    row = db.get(Checklist, checklist_id)
    if not row:
        raise HTTPException(status_code=404, detail="Checklist not found")
    items = deepcopy(row.items)
    for item in items:
        if item["id"] == item_id:
            item["manual_done"] = payload.completed
            item["done"] = payload.completed or item.get("available", False)
            break
    else:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    row.items = items
    db.commit()
    db.refresh(row)
    scheme = db.get(Scheme, row.scheme_id)
    return pack_checklist(row, scheme, db.scalars(select(Document)).all())
