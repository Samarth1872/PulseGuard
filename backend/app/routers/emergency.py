"""Emergency contacts and SOS event endpoints."""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EmergencyContact, Patient, SOSEvent, TelegramConfig
from app.schemas import EmergencyContactIn, EmergencyContactOut, SOSEventOut, SOSRequest
from app.security import get_current_patient
from app.services.telegram_service import send_telegram_message

router = APIRouter(prefix="/api", tags=["Emergency"])


@router.get("/emergency-contacts", response_model=List[EmergencyContactOut])
def list_emergency_contacts(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    contacts = (
        db.query(EmergencyContact)
        .filter(EmergencyContact.patient_id == patient.id)
        .order_by(EmergencyContact.is_primary.desc(), EmergencyContact.created_at.asc())
        .all()
    )
    return [EmergencyContactOut.model_validate(c) for c in contacts]


@router.post("/emergency-contacts", response_model=EmergencyContactOut, status_code=status.HTTP_201_CREATED)
def create_emergency_contact(
    payload: EmergencyContactIn,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    if payload.is_primary:
        db.query(EmergencyContact).filter(EmergencyContact.patient_id == patient.id).update(
            {"is_primary": False}
        )
    contact = EmergencyContact(patient_id=patient.id, **payload.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return EmergencyContactOut.model_validate(contact)


@router.delete("/emergency-contacts/{contact_id}")
def delete_emergency_contact(
    contact_id: int,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    contact = (
        db.query(EmergencyContact)
        .filter(EmergencyContact.id == contact_id, EmergencyContact.patient_id == patient.id)
        .first()
    )
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency contact not found.")
    db.delete(contact)
    db.commit()
    return {"message": "Emergency contact deleted."}


@router.post("/emergency/sos", response_model=SOSEventOut, status_code=status.HTTP_201_CREATED)
def trigger_sos(
    payload: SOSRequest,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    tg = db.query(TelegramConfig).filter(TelegramConfig.patient_id == patient.id).first()

    sent = False
    tg_status = "Caretaker Telegram is not configured."
    if tg and tg.enabled and tg.notify_on_sos and tg.chat_id:
        loc_line = ""
        if payload.latitude is not None and payload.longitude is not None:
            loc_line = f"\nLocation: {payload.latitude:.5f}, {payload.longitude:.5f}"
        msg = (
            f"URGENT SOS ALERT - PulseWatch\n"
            f"Patient: {patient.display_name} (ID #{patient.id})\n"
            f"Source: {payload.source}\n"
            f"Time: {now.strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"Note: {payload.note or 'Patient triggered SOS.'}"
            f"{loc_line}\n"
            f"Please contact the patient or emergency services immediately."
        )
        sent, tg_status = send_telegram_message(tg.chat_id, msg)
    elif tg and not tg.enabled:
        tg_status = "Telegram notifications are disabled in settings."

    event = SOSEvent(
        patient_id=patient.id,
        triggered_at=now,
        source=payload.source,
        note=payload.note,
        latitude=payload.latitude,
        longitude=payload.longitude,
        telegram_sent=sent,
        telegram_status=tg_status,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return SOSEventOut.model_validate(event)


@router.get("/emergency/sos-history", response_model=List[SOSEventOut])
def list_sos_history(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    events = (
        db.query(SOSEvent)
        .filter(SOSEvent.patient_id == patient.id)
        .order_by(SOSEvent.triggered_at.desc())
        .limit(30)
        .all()
    )
    return [SOSEventOut.model_validate(e) for e in events]
