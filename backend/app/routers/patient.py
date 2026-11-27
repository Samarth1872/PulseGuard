"""Patient profile endpoints (strictly scoped to authenticated patient)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Patient
from app.schemas import PatientOut, PatientProfileUpdate
from app.security import get_current_patient

router = APIRouter(prefix="/api/patient", tags=["Patient"])


@router.get("/profile", response_model=PatientOut)
def get_profile(patient: Patient = Depends(get_current_patient)):
    return PatientOut.model_validate(patient)


@router.put("/profile", response_model=PatientOut)
def update_profile(
    payload: PatientProfileUpdate,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return PatientOut.model_validate(patient)
