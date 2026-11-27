"""Rule-based unusual pattern detection engine (early-warning prototype)."""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models import (
    Alert,
    HealthRecord,
    Patient,
    PatientHealthProfile,
    PersonalBaseline,
    TelegramConfig,
)
from app.services.ai_rewriter import maybe_rewrite_alert_message
from app.services.telegram_service import notify_caretaker_for_alert


def _create_alert_if_new(
    db: Session,
    patient: Patient,
    telegram_config: Optional[TelegramConfig],
    *,
    alert_type: str,
    severity: str,
    title: str,
    observed_value: str,
    baseline_or_threshold: str,
    reason: str,
    recommended_next_step: str,
    metric_type: Optional[str],
    dedup_key: str,
) -> Optional[Alert]:
    existing = (
        db.query(Alert)
        .filter(
            Alert.patient_id == patient.id,
            Alert.is_resolved.is_(False),
            Alert.dedup_key == dedup_key,
        )
        .first()
    )
    if existing is not None:
        return None

    now = datetime.now(timezone.utc)
    rewritten = maybe_rewrite_alert_message(title, observed_value, reason, recommended_next_step)
    notified, notify_status = notify_caretaker_for_alert(
        patient=patient,
        config=telegram_config,
        alert_type=alert_type,
        title=title,
        observed_value=observed_value,
        reason=reason,
        recommended_next_step=recommended_next_step,
        timestamp_str=now.strftime("%Y-%m-%d %H:%M UTC"),
    )

    alert = Alert(
        patient_id=patient.id,
        alert_type=alert_type,
        severity=severity,
        title=title,
        observed_value=observed_value,
        baseline_or_threshold=baseline_or_threshold,
        reason=reason,
        recommended_next_step=recommended_next_step,
        metric_type=metric_type,
        dedup_key=dedup_key,
        is_resolved=False,
        caretaker_notified=notified,
        caretaker_notification_status=notify_status,
        ai_rewritten_message=rewritten,
        created_at=now,
    )
    db.add(alert)
    return alert


def evaluate_patterns(db: Session, patient: Patient) -> List[Alert]:
    now = datetime.now(timezone.utc)
    profile = db.query(PatientHealthProfile).filter(PatientHealthProfile.patient_id == patient.id).first()
    baseline = db.query(PersonalBaseline).filter(PersonalBaseline.patient_id == patient.id).first()
    telegram_config = db.query(TelegramConfig).filter(TelegramConfig.patient_id == patient.id).first()

    created_alerts: List[Alert] = []

    # 1. Repeatedly elevated heart rate (last 24 hours, real records only)
    hr_cutoff = now - timedelta(hours=24)
    recent_hr = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.patient_id == patient.id,
            HealthRecord.metric_type == "heart_rate",
            HealthRecord.is_simulated.is_(False),
            HealthRecord.recorded_at >= hr_cutoff,
        )
        .order_by(HealthRecord.recorded_at.desc())
        .limit(20)
        .all()
    )

    hr_threshold = None
    threshold_label = ""
    if profile and profile.clinician_hr_high_bpm:
        hr_threshold = float(profile.clinician_hr_high_bpm)
        threshold_label = f"Clinician threshold: {hr_threshold:.0f} bpm"
    elif baseline and baseline.status == "ready" and baseline.hr_p95:
        hr_threshold = max(95.0, float(baseline.hr_p95))
        threshold_label = f"Personal 95th-percentile HR: {hr_threshold:.0f} bpm"

    if hr_threshold is not None and recent_hr:
        elevated = [r for r in recent_hr if r.value > hr_threshold]
        if len(elevated) >= 3:
            peak = max(r.value for r in elevated)
            alert = _create_alert_if_new(
                db,
                patient,
                telegram_config,
                alert_type="elevated_heart_rate",
                severity="warning" if peak < hr_threshold + 20 else "high",
                title="Repeatedly Elevated Heart Rate",
                observed_value=f"{len(elevated)} readings above {hr_threshold:.0f} bpm (peak {peak:.0f} bpm)",
                baseline_or_threshold=threshold_label,
                reason="Multiple recent smartwatch heart-rate readings exceeded your configured/baseline range.",
                recommended_next_step="Rest in a comfortable position, hydrate, and re-check how you feel. Contact a clinician or emergency services if you feel chest discomfort or dizziness.",
                metric_type="heart_rate",
                dedup_key=f"elevated_hr_{now.date().isoformat()}",
            )
            if alert:
                created_alerts.append(alert)

    # 2. Significant activity reduction (compare yesterday's completed day against baseline or clinician minimum)
    yesterday = (now - timedelta(days=1)).date()
    step_records = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.patient_id == patient.id,
            HealthRecord.metric_type == "steps",
            HealthRecord.is_simulated.is_(False),
            HealthRecord.recorded_at >= now - timedelta(days=2),
        )
        .all()
    )
    steps_by_day = defaultdict(float)
    for rec in step_records:
        steps_by_day[rec.recorded_at.date().isoformat()] += float(rec.value)

    y_key = yesterday.isoformat()
    if y_key in steps_by_day:
        y_steps = steps_by_day[y_key]
        min_steps = None
        min_label = ""
        if profile and profile.clinician_min_daily_steps:
            min_steps = float(profile.clinician_min_daily_steps)
            min_label = f"Clinician minimum: {int(min_steps)} steps/day"
        elif baseline and baseline.status == "ready" and baseline.daily_steps_mean and baseline.daily_steps_mean >= 1000:
            min_steps = baseline.daily_steps_mean * 0.4
            min_label = f"40% of personal baseline ({int(baseline.daily_steps_mean)} steps/day)"

        if min_steps is not None and y_steps < min_steps:
            alert = _create_alert_if_new(
                db,
                patient,
                telegram_config,
                alert_type="activity_reduction",
                severity="info",
                title="Significant Activity Reduction",
                observed_value=f"{int(y_steps)} steps on {y_key}",
                baseline_or_threshold=min_label,
                reason="Daily step count dropped noticeably below your usual activity level.",
                recommended_next_step="Check if you felt unwell or forgot to wear your watch, and take light movement if comfortable.",
                metric_type="steps",
                dedup_key=f"activity_drop_{y_key}",
            )
            if alert:
                created_alerts.append(alert)

    # 3. Irregular sleep across 2-3 consecutive days (only when real sleep records exist)
    sleep_records = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.patient_id == patient.id,
            HealthRecord.metric_type == "sleep_duration",
            HealthRecord.is_simulated.is_(False),
            HealthRecord.recorded_at >= now - timedelta(days=5),
        )
        .order_by(HealthRecord.recorded_at.desc())
        .all()
    )
    if (
        len(sleep_records) >= 2
        and baseline
        and baseline.status == "ready"
        and baseline.avg_sleep_duration_min is not None
    ):
        dev_limit = float(profile.clinician_sleep_deviation_min if profile else 90)
        irregular_days = []
        for srec in sleep_records[:3]:
            diff = abs(float(srec.value) - float(baseline.avg_sleep_duration_min))
            if diff >= dev_limit:
                irregular_days.append(srec)

        if len(irregular_days) >= 2:
            latest_sleep = irregular_days[0]
            alert = _create_alert_if_new(
                db,
                patient,
                telegram_config,
                alert_type="irregular_sleep",
                severity="warning",
                title="Multi-Day Irregular Sleep Pattern",
                observed_value=f"{len(irregular_days)} recent nights deviated by >= {int(dev_limit)} min (latest {int(latest_sleep.value)} min)",
                baseline_or_threshold=f"Personal average: {int(baseline.avg_sleep_duration_min)} min",
                reason="Sleep duration deviated from your learned baseline across 2 or more recent days.",
                recommended_next_step="Review your sleep schedule reminders and discuss persistent sleep changes with your clinician.",
                metric_type="sleep_duration",
                dedup_key=f"irregular_sleep_{now.date().isoformat()}",
            )
            if alert:
                created_alerts.append(alert)

    # 4. Stale/missing health data check
    stale_hours = profile.clinician_stale_data_hours if profile else 24
    latest_real = (
        db.query(HealthRecord)
        .filter(HealthRecord.patient_id == patient.id, HealthRecord.is_simulated.is_(False))
        .order_by(HealthRecord.recorded_at.desc())
        .first()
    )
    if latest_real is not None:
        rec_at = latest_real.recorded_at
        if rec_at.tzinfo is None:
            rec_at = rec_at.replace(tzinfo=timezone.utc)
        hours_since = (now - rec_at).total_seconds() / 3600.0
        if hours_since > stale_hours:
            alert = _create_alert_if_new(
                db,
                patient,
                telegram_config,
                alert_type="stale_data",
                severity="info",
                title="Stale Smartwatch Data",
                observed_value=f"No real records for {int(hours_since)} hours",
                baseline_or_threshold=f"Configured threshold: {stale_hours} hours",
                reason="No recent Fire-Boltt / Health Connect sync has been received within the expected window.",
                recommended_next_step="Open Da Fit, Google Fit, and the PulseWatch Android app to run a manual sync.",
                metric_type=None,
                dedup_key=f"stale_data_{now.date().isoformat()}",
            )
            if alert:
                created_alerts.append(alert)

    if created_alerts:
        db.commit()
    return created_alerts
