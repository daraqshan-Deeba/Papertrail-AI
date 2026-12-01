from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.algorithms.eligibility_engine import evaluate
from backend.app.dependencies import get_db
from backend.app.models import Assessment, Scheme
from backend.app.schemas import EligibilityRequest

router = APIRouter(prefix="/api/v1/eligibility", tags=["eligibility"])


@router.post("/assess")
def assess(payload: EligibilityRequest, db: Session = Depends(get_db)):
    scheme = db.get(Scheme, payload.scheme_id)
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    result = evaluate(scheme.eligibility, payload.answers)
    assessment = Assessment(scheme_id=scheme.id, answers=payload.answers, result=result["result"], details=result["criteria"])
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return {"id": assessment.id, **result}
