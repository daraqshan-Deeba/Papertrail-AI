from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.dependencies import get_db
from backend.app.models import Scheme

router = APIRouter(prefix="/api/v1/schemes", tags=["schemes"])


@router.get("")
def list_schemes(search: str | None = None, category: str | None = None, location: str | None = None, db: Session = Depends(get_db)):
    schemes = db.scalars(select(Scheme).order_by(Scheme.name)).all()
    query = (search or "").casefold().strip()
    return [scheme for scheme in schemes if (not query or query in f"{scheme.name} {scheme.description} {scheme.department}".casefold()) and (not category or scheme.category.casefold() == category.casefold()) and (not location or location.casefold() in scheme.location.casefold())]


@router.get("/{scheme_id}")
def get_scheme(scheme_id: str, db: Session = Depends(get_db)):
    scheme = db.get(Scheme, scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return scheme
