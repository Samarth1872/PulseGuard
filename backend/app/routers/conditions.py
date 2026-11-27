"""Asthma and heart-condition support endpoints."""

from datetime import datetime, timezone
import json
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import InhalerLog, Patient, PatientHealthProfile, SymptomLog
from app.schemas import (
    HealthProfileOut,
    HealthProfileUpdate,
    InhalerLogIn,
    InhalerLogOut,
    SymptomLogIn,
    SymptomLogOut,
)
from app.security import get_current_patient

router = APIRouter(prefix="/api/conditions", tags=["Conditions"])


def _profile_to_out(profile: PatientHealthProfile) -> HealthProfileOut:
    reminders = []
    if profile.monitoring_reminders_json:
        try:
            reminders = json.loads(profile.monitoring_reminders_json)
        except json.JSONDecodeError:
            reminders = []
    return HealthProfileOut(
        has_asthma=profile.has_asthma,
        has_heart_condition=profile.has_heart_condition,
        heart_condition_notes=profile.heart_condition_notes,
        asthma_action_plan=profile.asthma_action_plan,
        clinician_hr_high_bpm=profile.clinician_hr_high_bpm,
        clinician_hr_low_bpm=profile.clinician_hr_low_bpm,
        clinician_min_daily_steps=profile.clinician_min_daily_steps,
        clinician_sleep_deviation_min=profile.clinician_sleep_deviation_min,
        clinician_stale_data_hours=profile.clinician_stale_data_hours,
        monitoring_reminders=reminders,
        updated_at=profile.updated_at,
    )


def _symptom_to_out(log: SymptomLog) -> SymptomLogOut:
    triggers = []
    if log.triggers_json:
        try:
            triggers = json.loads(log.triggers_json)
        except json.JSONDecodeError:
            triggers = []

    guidance = None
    if log.severity == "severe" or (log.breathlessness and log.chest_discomfort):
        guidance = (
            "You logged severe symptoms or chest discomfort with breathlessness. "
            "Seek emergency medical assistance immediately rather than waiting for automated alerts."
        )
    elif log.chest_discomfort or log.dizziness:
        guidance = (
            "If chest discomfort or dizziness worsens or persists, contact emergency medical services promptly."
        )

    return SymptomLogOut(
        id=log.id,
        condition_type=log.condition_type,
        symptom_name=log.symptom_name,
        severity=log.severity,
        wheezing=log.wheezing,
        coughing=log.coughing,
        breathlessness=log.breathlessness,
        chest_discomfort=log.chest_discomfort,
        dizziness=log.dizziness,
        palpitations=log.palpitations,
        triggers=triggers,
        weather_temp_c=log.weather_temp_c,
        weather_humidity=log.weather_humidity,
        weather_condition=log.weather_condition,
        notes=log.notes,
        recorded_at=log.recorded_at,
        emergency_guidance=guidance,
    )


@router.get("/profile", response_model=HealthProfileOut)
def get_health_profile(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    profile = db.query(PatientHealthProfile).filter(PatientHealthProfile.patient_id == patient.id).first()
    if profile is None:
        profile = PatientHealthProfile(patient_id=patient.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return _profile_to_out(profile)


@router.put("/profile", response_model=HealthProfileOut)
def update_health_profile(
    payload: HealthProfileUpdate,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    profile = db.query(PatientHealthProfile).filter(PatientHealthProfile.patient_id == patient.id).first()
    if profile is None:
        profile = PatientHealthProfile(patient_id=patient.id)
        db.add(profile)
        db.flush()

    data = payload.model_dump(exclude_unset=True)
    if "monitoring_reminders" in data:
        profile.monitoring_reminders_json = json.dumps(data.pop("monitoring_reminders") or [])
    for k, v in data.items():
        setattr(profile, k, v)

    db.commit()
    db.refresh(profile)
    return _profile_to_out(profile)


@router.get("/symptoms", response_model=List[SymptomLogOut])
def list_symptoms(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(SymptomLog)
        .filter(SymptomLog.patient_id == patient.id)
        .order_by(SymptomLog.recorded_at.desc())
        .limit(100)
        .all()
    )
    return [_symptom_to_out(l) for l in logs]


@router.post("/symptoms", response_model=SymptomLogOut, status_code=status.HTTP_201_CREATED)
def log_symptom(
    payload: SymptomLogIn,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    log = SymptomLog(
        patient_id=patient.id,
        condition_type=payload.condition_type,
        symptom_name=payload.symptom_name,
        severity=payload.severity,
        wheezing=payload.wheezing,
        coughing=payload.coughing,
        breathlessness=payload.breathlessness,
        chest_discomfort=payload.chest_discomfort,
        dizziness=payload.dizziness,
        palpitations=payload.palpitations,
        triggers_json=json.dumps(payload.triggers),
        weather_temp_c=payload.weather_temp_c,
        weather_humidity=payload.weather_humidity,
        weather_condition=payload.weather_condition,
        notes=payload.notes,
        recorded_at=payload.recorded_at or datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return _symptom_to_out(log)


@router.get("/inhaler", response_model=List[InhalerLogOut])
def list_inhaler_logs(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(InhalerLog)
        .filter(InhalerLog.patient_id == patient.id)
        .order_by(InhalerLog.recorded_at.desc())
        .limit(100)
        .all()
    )
    return [InhalerLogOut.model_validate(l) for l in logs]


@router.post("/inhaler", response_model=InhalerLogOut, status_code=status.HTTP_201_CREATED)
def log_inhaler_use(
    payload: InhalerLogIn,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    log = InhalerLog(
        patient_id=patient.id,
        inhaler_type=payload.inhaler_type,
        puffs=payload.puffs,
        reason=payload.reason,
        notes=payload.notes,
        recorded_at=payload.recorded_at or datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return InhalerLogOut.model_validate(log)
