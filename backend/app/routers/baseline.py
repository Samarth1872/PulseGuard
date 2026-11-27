"""Personal baseline endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Patient, PersonalBaseline
from app.schemas import BaselineOut
from app.security import get_current_patient
from app.services.baseline_service import recompute_personal_baseline

router = APIRouter(prefix="/api/baseline", tags=["Baseline"])


@router.get("", response_model=BaselineOut)
def get_baseline(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    baseline = db.query(PersonalBaseline).filter(PersonalBaseline.patient_id == patient.id).first()
    if baseline is None:
        baseline = recompute_personal_baseline(db, patient.id)
    return BaselineOut.model_validate(baseline)


@router.post("/recalculate", response_model=BaselineOut)
def recalculate_baseline(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    baseline = recompute_personal_baseline(db, patient.id)
    return BaselineOut.model_validate(baseline)
