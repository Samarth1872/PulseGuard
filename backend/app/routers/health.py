"""Health records ingestion, latest summary, history, and CSV test-data import."""

import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Device, HealthRecord, Patient, PatientHealthProfile, SyncHistory
from app.schemas import (
    HealthIngestRequest,
    HealthIngestResponse,
    HealthRecordOut,
    LatestHealthResponse,
    LatestMetricCard,
)
from app.security import get_current_patient
from app.services.baseline_service import recompute_personal_baseline
from app.services.pattern_engine import evaluate_patterns

router = APIRouter(prefix="/api/health", tags=["Health"])


def _validate_record_value(metric_type: str, value: float) -> Optional[str]:
    if metric_type == "heart_rate" and not (25 <= value <= 240):
        return f"Heart rate {value} out of valid range (25-240 bpm)"
    if metric_type == "steps" and not (0 <= value <= 150000):
        return f"Steps {value} out of valid range (0-150000)"
    if metric_type == "sleep_duration" and not (10 <= value <= 1440):
        return f"Sleep duration {value} out of valid range (10-1440 min)"
    if metric_type == "spo2" and not (50 <= value <= 100):
        return f"SpO2 {value} out of valid range (50-100%)"
    return None


def _make_external_id(patient_id: int, metric_type: str, recorded_at: datetime, source_package: str, value: float) -> str:
    raw = f"{patient_id}|{metric_type}|{recorded_at.isoformat()}|{source_package}|{value}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:48]


def _get_or_create_device(
    db: Session,
    patient_id: int,
    device_name: str,
    manufacturer: Optional[str],
    model: Optional[str],
    source_package: str,
    origin_type: str,
) -> Device:
    device = (
        db.query(Device)
        .filter(
            Device.patient_id == patient_id,
            Device.device_name == device_name,
            Device.origin_type == origin_type,
        )
        .first()
    )
    if device is None:
        device = Device(
            patient_id=patient_id,
            device_name=device_name,
            manufacturer=manufacturer,
            model=model,
            source_package=source_package,
            origin_type=origin_type,
            last_sync_status="success",
        )
        db.add(device)
        db.flush()
    return device


@router.post("/ingest", response_model=HealthIngestResponse)
def ingest_health_records(
    payload: HealthIngestRequest,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    device = _get_or_create_device(
        db=db,
        patient_id=patient.id,
        device_name=payload.device_name,
        manufacturer=payload.manufacturer,
        model=payload.model,
        source_package=payload.source_package,
        origin_type=payload.origin_type,
    )

    inserted = 0
    deduplicated = 0
    rejected = 0
    rejected_reasons: List[str] = []
    has_real_records = False

    for rec in payload.records:
        err = _validate_record_value(rec.metric_type, rec.value)
        if err:
            rejected += 1
            if len(rejected_reasons) < 10:
                rejected_reasons.append(err)
            continue

        rec_at = rec.recorded_at if rec.recorded_at.tzinfo else rec.recorded_at.replace(tzinfo=timezone.utc)
        ext_id = rec.external_record_id or _make_external_id(
            patient.id, rec.metric_type, rec_at, rec.source_package, rec.value
        )

        exists = (
            db.query(HealthRecord.id)
            .filter(
                HealthRecord.patient_id == patient.id,
                HealthRecord.metric_type == rec.metric_type,
                HealthRecord.external_record_id == ext_id,
            )
            .first()
        )
        if exists is not None:
            deduplicated += 1
            continue

        new_rec = HealthRecord(
            patient_id=patient.id,
            device_id=device.id,
            metric_type=rec.metric_type,
            value=float(rec.value),
            unit=rec.unit,
            recorded_at=rec_at,
            end_time=rec.end_time,
            bedtime_minute_of_day=rec.bedtime_minute_of_day,
            wake_minute_of_day=rec.wake_minute_of_day,
            source_package=rec.source_package,
            source_device=rec.source_device or payload.device_name,
            origin_type=rec.origin_type,
            is_simulated=rec.is_simulated,
            external_record_id=ext_id,
            metadata_json=json.dumps(rec.metadata) if rec.metadata else None,
        )
        db.add(new_rec)
        inserted += 1
        if not rec.is_simulated:
            has_real_records = True

    device.last_sync_at = now
    device.last_sync_status = "success" if rejected == 0 else "partial"

    db.add(
        SyncHistory(
            patient_id=patient.id,
            device_id=device.id,
            sync_source=payload.origin_type,
            records_received=len(payload.records),
            records_inserted=inserted,
            records_deduplicated=deduplicated,
            records_rejected=rejected,
            status="success" if rejected == 0 else "partial",
            error_message="; ".join(rejected_reasons) if rejected_reasons else None,
            synced_at=now,
        )
    )
    db.commit()

    alerts_triggered = 0
    if has_real_records and inserted > 0:
        recompute_personal_baseline(db, patient.id)
        alerts_triggered = len(evaluate_patterns(db, patient))

    return HealthIngestResponse(
        records_received=len(payload.records),
        records_inserted=inserted,
        records_deduplicated=deduplicated,
        records_rejected=rejected,
        rejected_reasons=rejected_reasons,
        alerts_triggered=alerts_triggered,
        last_sync_at=now,
    )


@router.get("/latest", response_model=LatestHealthResponse)
def get_latest_health(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)

    def _latest_real(metric: str) -> Optional[HealthRecord]:
        return (
            db.query(HealthRecord)
            .filter(
                HealthRecord.patient_id == patient.id,
                HealthRecord.metric_type == metric,
                HealthRecord.is_simulated.is_(False),
            )
            .order_by(HealthRecord.recorded_at.desc())
            .first()
        )

    hr = _latest_real("heart_rate")
    hr_card = (
        LatestMetricCard(
            available=True,
            value=hr.value,
            unit=hr.unit,
            recorded_at=hr.recorded_at,
            source_package=hr.source_package,
            source_device=hr.source_device,
            origin_type=hr.origin_type,
        )
        if hr
        else LatestMetricCard(available=False, note="Not available yet. Sync Fire-Boltt Ninja 2 via Health Connect.")
    )

    # Sum today's real steps (avoiding double-counting by deduplicated external_record_id)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_steps_rows = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.patient_id == patient.id,
            HealthRecord.metric_type == "steps",
            HealthRecord.is_simulated.is_(False),
            HealthRecord.recorded_at >= today_start,
        )
        .order_by(HealthRecord.recorded_at.desc())
        .all()
    )
    if today_steps_rows:
        total_steps = sum(r.value for r in today_steps_rows)
        latest_step = today_steps_rows[0]
        steps_card = LatestMetricCard(
            available=True,
            value=round(total_steps, 0),
            unit="steps",
            recorded_at=latest_step.recorded_at,
            source_package=latest_step.source_package,
            source_device=latest_step.source_device,
            origin_type=latest_step.origin_type,
        )
    else:
        steps_card = LatestMetricCard(available=False, note="Not available for today.")

    sleep = _latest_real("sleep_duration")
    sleep_card = (
        LatestMetricCard(
            available=True,
            value=sleep.value,
            unit=sleep.unit,
            recorded_at=sleep.recorded_at,
            source_package=sleep.source_package,
            source_device=sleep.source_device,
            origin_type=sleep.origin_type,
        )
        if sleep
        else LatestMetricCard(available=False, note="Not available. No Health Connect sleep records synced.")
    )

    spo2 = _latest_real("spo2")
    spo2_card = (
        LatestMetricCard(
            available=True,
            value=spo2.value,
            unit=spo2.unit,
            recorded_at=spo2.recorded_at,
            source_package=spo2.source_package,
            source_device=spo2.source_device,
            origin_type=spo2.origin_type,
        )
        if spo2
        else LatestMetricCard(available=False, note="Not available. No Health Connect SpO2 records synced.")
    )

    wearing_card = LatestMetricCard(
        available=False,
        note="Not available from Fire-Boltt Ninja 2 / Health Connect. See ESP32 Simulation tab for demo only.",
    )

    latest_sync = (
        db.query(SyncHistory)
        .filter(SyncHistory.patient_id == patient.id)
        .order_by(SyncHistory.synced_at.desc())
        .first()
    )
    last_sync_at = latest_sync.synced_at if latest_sync else None

    profile = db.query(PatientHealthProfile).filter(PatientHealthProfile.patient_id == patient.id).first()
    stale_hours = profile.clinician_stale_data_hours if profile else 24
    is_stale = True
    if last_sync_at is not None:
        sync_dt = last_sync_at if last_sync_at.tzinfo else last_sync_at.replace(tzinfo=timezone.utc)
        is_stale = (now - sync_dt).total_seconds() > stale_hours * 3600

    return LatestHealthResponse(
        heart_rate=hr_card,
        steps_today=steps_card,
        sleep_last=sleep_card,
        spo2=spo2_card,
        wearing_status=wearing_card,
        last_sync_at=last_sync_at,
        is_data_stale=is_stale,
    )


@router.get("/history", response_model=List[HealthRecordOut])
def get_health_history(
    metric_type: Optional[str] = Query(default=None),
    days: int = Query(default=14, ge=1, le=365),
    include_simulated: bool = Query(default=False),
    limit: int = Query(default=500, ge=1, le=2000),
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    q = db.query(HealthRecord).filter(
        HealthRecord.patient_id == patient.id,
        HealthRecord.recorded_at >= cutoff,
    )
    if metric_type:
        q = q.filter(HealthRecord.metric_type == metric_type)
    if not include_simulated:
        q = q.filter(HealthRecord.is_simulated.is_(False))

    rows = q.order_by(HealthRecord.recorded_at.asc()).limit(limit).all()
    return [HealthRecordOut.model_validate(r) for r in rows]


@router.post("/import-csv", response_model=HealthIngestResponse)
async def import_csv_test_data(
    metric_type: str = Form(...),
    file: UploadFile = File(...),
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    if metric_type not in {"heart_rate", "steps", "sleep_duration", "spo2"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid metric_type. Must be heart_rate, steps, sleep_duration, or spo2.",
        )

    raw_bytes = await file.read()
    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="CSV file must be UTF-8 encoded.") from exc

    reader = csv.DictReader(io.StringIO(text))
    now = datetime.now(timezone.utc)
    device = _get_or_create_device(
        db=db,
        patient_id=patient.id,
        device_name="CSV Test Import",
        manufacturer="PulseWatch Test",
        model="CSV",
        source_package="csv.test.import",
        origin_type="csv_import",
    )

    received = 0
    inserted = 0
    deduplicated = 0
    rejected = 0
    rejected_reasons: List[str] = []

    default_units = {
        "heart_rate": "bpm",
        "steps": "steps",
        "sleep_duration": "min",
        "spo2": "%",
    }

    for row in reader:
        received += 1
        try:
            ts_str = (row.get("recorded_at") or row.get("timestamp") or "").strip()
            val_str = (row.get("value") or "").strip()
            if not ts_str or not val_str:
                raise ValueError("Missing recorded_at/timestamp or value")
            rec_at = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            if rec_at.tzinfo is None:
                rec_at = rec_at.replace(tzinfo=timezone.utc)
            val = float(val_str)
            err = _validate_record_value(metric_type, val)
            if err:
                raise ValueError(err)
            unit = (row.get("unit") or default_units[metric_type]).strip()
            ext_id = (row.get("external_record_id") or "").strip() or _make_external_id(
                patient.id, metric_type, rec_at, "csv.test.import", val
            )
        except ValueError as exc:
            rejected += 1
            if len(rejected_reasons) < 10:
                rejected_reasons.append(f"Row {received}: {exc}")
            continue

        exists = (
            db.query(HealthRecord.id)
            .filter(
                HealthRecord.patient_id == patient.id,
                HealthRecord.metric_type == metric_type,
                HealthRecord.external_record_id == ext_id,
            )
            .first()
        )
        if exists is not None:
            deduplicated += 1
            continue

        bed_min = int(row["bedtime_minute_of_day"]) if row.get("bedtime_minute_of_day") else None
        wake_min = int(row["wake_minute_of_day"]) if row.get("wake_minute_of_day") else None

        db.add(
            HealthRecord(
                patient_id=patient.id,
                device_id=device.id,
                metric_type=metric_type,
                value=val,
                unit=unit,
                recorded_at=rec_at,
                bedtime_minute_of_day=bed_min,
                wake_minute_of_day=wake_min,
                source_package="csv.test.import",
                source_device="CSV Test Data",
                origin_type="csv_import",
                is_simulated=True,
                external_record_id=ext_id,
                metadata_json=json.dumps({"csv_filename": file.filename, "test_data": True}),
            )
        )
        inserted += 1

    device.last_sync_at = now
    device.last_sync_status = "success" if rejected == 0 else "partial"
    db.add(
        SyncHistory(
            patient_id=patient.id,
            device_id=device.id,
            sync_source="csv_import",
            records_received=received,
            records_inserted=inserted,
            records_deduplicated=deduplicated,
            records_rejected=rejected,
            status="success" if rejected == 0 else "partial",
            error_message="; ".join(rejected_reasons) if rejected_reasons else None,
            synced_at=now,
        )
    )
    db.commit()

    return HealthIngestResponse(
        records_received=received,
        records_inserted=inserted,
        records_deduplicated=deduplicated,
        records_rejected=rejected,
        rejected_reasons=rejected_reasons,
        alerts_triggered=0,
        last_sync_at=now,
    )
