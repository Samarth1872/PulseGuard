"""Telegram configuration, weather context, and ESP32 hardware simulation endpoints."""

from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Patient, SimulationEvent, TelegramConfig
from app.schemas import (
    SimulationEventIn,
    SimulationEventOut,
    TelegramConfigOut,
    TelegramConfigUpdate,
)
from app.security import get_current_patient
from app.services.telegram_service import send_telegram_message
from app.services.weather_service import fetch_current_weather

router = APIRouter(prefix="/api/integrations", tags=["Integrations"])


@router.get("/telegram", response_model=TelegramConfigOut)
def get_telegram_config(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    cfg = db.query(TelegramConfig).filter(TelegramConfig.patient_id == patient.id).first()
    if cfg is None:
        cfg = TelegramConfig(patient_id=patient.id)
        db.add(cfg)
        db.commit()
        db.refresh(cfg)

    return TelegramConfigOut(
        caretaker_name=cfg.caretaker_name,
        chat_id=cfg.chat_id,
        enabled=cfg.enabled,
        notify_on_high_hr=cfg.notify_on_high_hr,
        notify_on_irregular_sleep=cfg.notify_on_irregular_sleep,
        notify_on_sos=cfg.notify_on_sos,
        notify_on_sync_stale=cfg.notify_on_sync_stale,
        notify_on_pattern_alerts=cfg.notify_on_pattern_alerts,
        bot_configured=bool((settings.TELEGRAM_BOT_TOKEN or "").strip()),
    )


@router.put("/telegram", response_model=TelegramConfigOut)
def update_telegram_config(
    payload: TelegramConfigUpdate,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    cfg = db.query(TelegramConfig).filter(TelegramConfig.patient_id == patient.id).first()
    if cfg is None:
        cfg = TelegramConfig(patient_id=patient.id)
        db.add(cfg)
        db.flush()

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(cfg, k, v)
    db.commit()
    db.refresh(cfg)

    return TelegramConfigOut(
        caretaker_name=cfg.caretaker_name,
        chat_id=cfg.chat_id,
        enabled=cfg.enabled,
        notify_on_high_hr=cfg.notify_on_high_hr,
        notify_on_irregular_sleep=cfg.notify_on_irregular_sleep,
        notify_on_sos=cfg.notify_on_sos,
        notify_on_sync_stale=cfg.notify_on_sync_stale,
        notify_on_pattern_alerts=cfg.notify_on_pattern_alerts,
        bot_configured=bool((settings.TELEGRAM_BOT_TOKEN or "").strip()),
    )


@router.post("/telegram/test")
def test_telegram_notification(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    cfg = db.query(TelegramConfig).filter(TelegramConfig.patient_id == patient.id).first()
    if cfg is None or not cfg.chat_id:
        return {"sent": False, "status": "Caretaker chat_id is not configured."}
    sent, msg = send_telegram_message(
        cfg.chat_id,
        f"PulseWatch Test Notification for {patient.display_name}: Telegram caretaker alerts are connected.",
    )
    return {"sent": sent, "status": msg}


@router.get("/weather")
def get_weather_context(
    lat: Optional[float] = Query(default=None, ge=-90, le=90),
    lon: Optional[float] = Query(default=None, ge=-180, le=180),
    city: Optional[str] = Query(default=None),
    patient: Patient = Depends(get_current_patient),
):
    use_lat = lat if lat is not None else patient.latitude
    use_lon = lon if lon is not None else patient.longitude
    use_city = city if city is not None else patient.city
    return fetch_current_weather(latitude=use_lat, longitude=use_lon, city=use_city)


@router.get("/simulation", response_model=List[SimulationEventOut])
def list_simulation_events(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    events = (
        db.query(SimulationEvent)
        .filter(SimulationEvent.patient_id == patient.id)
        .order_by(SimulationEvent.recorded_at.desc())
        .limit(50)
        .all()
    )
    return [SimulationEventOut.model_validate(e) for e in events]


@router.post("/simulation", response_model=SimulationEventOut, status_code=status.HTTP_201_CREATED)
def record_simulation_event(
    payload: SimulationEventIn,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    led_state = "green"
    buzzer_state = "off"

    if payload.sos_pressed:
        led_state = "red_blink"
        buzzer_state = "siren"
    elif payload.wearing_status == "removed":
        led_state = "amber_blink"
        buzzer_state = "chirp"
    elif payload.simulated_hr is not None and payload.simulated_hr > 115:
        led_state = "red"
        buzzer_state = "beep"

    event = SimulationEvent(
        patient_id=patient.id,
        device_label=payload.device_label,
        simulated_hr=payload.simulated_hr,
        simulated_steps=payload.simulated_steps,
        wearing_status=payload.wearing_status,
        sos_pressed=payload.sos_pressed,
        led_state=led_state,
        buzzer_state=buzzer_state,
        notes=payload.notes,
        recorded_at=datetime.now(timezone.utc),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return SimulationEventOut.model_validate(event)
