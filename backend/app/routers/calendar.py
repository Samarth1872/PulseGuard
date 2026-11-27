"""Patient calendar and reminders endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CalendarEvent, Patient
from app.schemas import CalendarEventIn, CalendarEventOut
from app.security import get_current_patient

router = APIRouter(prefix="/api/calendar", tags=["Calendar"])


@router.get("", response_model=List[CalendarEventOut])
def list_calendar_events(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    events = (
        db.query(CalendarEvent)
        .filter(CalendarEvent.patient_id == patient.id)
        .order_by(CalendarEvent.start_at.asc())
        .all()
    )
    return [CalendarEventOut.model_validate(e) for e in events]


@router.post("", response_model=CalendarEventOut, status_code=status.HTTP_201_CREATED)
def create_calendar_event(
    payload: CalendarEventIn,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    event = CalendarEvent(
        patient_id=patient.id,
        **payload.model_dump(),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return CalendarEventOut.model_validate(event)


@router.put("/{event_id}", response_model=CalendarEventOut)
def update_calendar_event(
    event_id: int,
    payload: CalendarEventIn,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    event = (
        db.query(CalendarEvent)
        .filter(CalendarEvent.id == event_id, CalendarEvent.patient_id == patient.id)
        .first()
    )
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calendar event not found.")

    for k, v in payload.model_dump().items():
        setattr(event, k, v)
    db.commit()
    db.refresh(event)
    return CalendarEventOut.model_validate(event)


@router.delete("/{event_id}")
def delete_calendar_event(
    event_id: int,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    event = (
        db.query(CalendarEvent)
        .filter(CalendarEvent.id == event_id, CalendarEvent.patient_id == patient.id)
        .first()
    )
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calendar event not found.")
    db.delete(event)
    db.commit()
    return {"message": "Calendar event deleted."}
