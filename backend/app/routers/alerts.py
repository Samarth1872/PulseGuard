"""Health alerts and pattern evaluation endpoints."""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert, Patient
from app.schemas import AlertOut
from app.security import get_current_patient
from app.services.pattern_engine import evaluate_patterns

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertOut])
def list_alerts(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    alerts = (
        db.query(Alert)
        .filter(Alert.patient_id == patient.id)
        .order_by(Alert.created_at.desc())
        .limit(100)
        .all()
    )
    return [AlertOut.model_validate(a) for a in alerts]


@router.post("/evaluate", response_model=List[AlertOut])
def run_pattern_evaluation(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    created = evaluate_patterns(db, patient)
    return [AlertOut.model_validate(a) for a in created]


@router.get("/{alert_id}", response_model=AlertOut)
def get_alert(
    alert_id: int,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.patient_id == patient.id).first()
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")
    return AlertOut.model_validate(alert)


@router.post("/{alert_id}/resolve", response_model=AlertOut)
def resolve_alert(
    alert_id: int,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.patient_id == patient.id).first()
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")
    alert.is_resolved = True
    if alert.acknowledged_at is None:
        alert.acknowledged_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(alert)
    return AlertOut.model_validate(alert)
