"""Device connection and synchronization status endpoints."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Device, Patient, PatientHealthProfile, SyncHistory
from app.schemas import DeviceOut, DeviceStatusResponse, DeviceSyncRequest, SyncHistoryOut
from app.security import get_current_patient

router = APIRouter(prefix="/api/device", tags=["Device"])


@router.post("/sync", response_model=DeviceOut)
def record_device_sync(
    payload: DeviceSyncRequest,
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    device = (
        db.query(Device)
        .filter(
            Device.patient_id == patient.id,
            Device.device_name == payload.device_name,
            Device.origin_type == payload.origin_type,
        )
        .first()
    )
    if device is None:
        device = Device(
            patient_id=patient.id,
            device_name=payload.device_name,
            manufacturer=payload.manufacturer,
            model=payload.model,
            source_package=payload.source_package,
            origin_type=payload.origin_type,
            sync_interval_minutes=payload.sync_interval_minutes,
        )
        db.add(device)
        db.flush()

    device.last_sync_at = now
    device.last_sync_status = payload.status
    device.sync_interval_minutes = payload.sync_interval_minutes

    db.add(
        SyncHistory(
            patient_id=patient.id,
            device_id=device.id,
            sync_source=payload.origin_type,
            records_received=0,
            records_inserted=0,
            records_deduplicated=0,
            records_rejected=0,
            status=payload.status,
            error_message=payload.error_message,
            synced_at=now,
        )
    )
    db.commit()
    db.refresh(device)
    return DeviceOut.model_validate(device)


@router.get("/status", response_model=DeviceStatusResponse)
def get_device_status(
    patient: Patient = Depends(get_current_patient),
    db: Session = Depends(get_db),
):
    devices = (
        db.query(Device)
        .filter(Device.patient_id == patient.id)
        .order_by(Device.last_sync_at.desc())
        .all()
    )
    recent_syncs = (
        db.query(SyncHistory)
        .filter(SyncHistory.patient_id == patient.id)
        .order_by(SyncHistory.synced_at.desc())
        .limit(15)
        .all()
    )
    last_sync_at = recent_syncs[0].synced_at if recent_syncs else None

    profile = db.query(PatientHealthProfile).filter(PatientHealthProfile.patient_id == patient.id).first()
    stale_hours = profile.clinician_stale_data_hours if profile else 24
    is_stale = True
    if last_sync_at is not None:
        dt = last_sync_at if last_sync_at.tzinfo else last_sync_at.replace(tzinfo=timezone.utc)
        is_stale = (datetime.now(timezone.utc) - dt).total_seconds() > stale_hours * 3600

    return DeviceStatusResponse(
        devices=[DeviceOut.model_validate(d) for d in devices],
        recent_syncs=[SyncHistoryOut.model_validate(s) for s in recent_syncs],
        last_sync_at=last_sync_at,
        is_stale=is_stale,
    )
