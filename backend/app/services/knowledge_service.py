import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import Scheme


def retrieve_schemes(db: Session, question: str, limit: int = 3) -> list[Scheme]:
    tokens = {token for token in re.findall(r"[a-z0-9]+", question.casefold()) if len(token) > 2}
    if not tokens:
        return []
    ranked: list[tuple[int, Scheme]] = []
    for scheme in db.scalars(select(Scheme)).all():
        searchable = " ".join([
            scheme.name,
            scheme.description,
            scheme.category,
            scheme.department,
            *scheme.beneficiaries,
            *scheme.required_documents,
            *scheme.application_steps,
            *(item.get("label", "") for item in scheme.eligibility),
        ]).casefold()
        score = sum(1 for token in tokens if token in searchable)
        if score:
            ranked.append((score, scheme))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [scheme for _, scheme in ranked[:limit]]


def scheme_context(scheme: Scheme) -> dict:
    return {
        "id": scheme.id,
        "name": scheme.name,
        "description": scheme.description,
        "department": scheme.department,
        "category": scheme.category,
        "beneficiaries": scheme.beneficiaries,
        "eligibility": scheme.eligibility,
        "required_documents": scheme.required_documents,
        "application_steps": scheme.application_steps,
        "official_url": scheme.official_url,
        "sources": scheme.sources,
        "verification_status": scheme.verification_status,
        "last_verified": scheme.last_verified,
    }


def local_answer(scheme: Scheme, question: str) -> str:
    tokens = set(re.findall(r"[a-z0-9]+", question.casefold()))
    if tokens & {"document", "documents", "paper", "papers"}:
        return "Documents listed in this record: " + (", ".join(scheme.required_documents) or "No document list is available.")
    if tokens & {"eligible", "eligibility", "criteria", "qualify", "requirement", "requirements"}:
        return "Criteria listed in this record: " + ("; ".join(item["label"] for item in scheme.eligibility) or "No eligibility criteria are available.")
    if tokens & {"apply", "application", "steps", "procedure"}:
        return "Steps listed in this record: " + ("; ".join(scheme.application_steps) or "No application steps are available.")
    if tokens & {"who", "beneficiary", "beneficiaries"}:
        return "Beneficiaries listed in this record: " + (", ".join(scheme.beneficiaries) or "No beneficiary information is available.")
    return f"{scheme.name}: {scheme.description}"
