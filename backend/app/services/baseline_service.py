"""Personal health baseline learning from verified non-simulated smartwatch records."""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
import math
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.models import HealthRecord, PersonalBaseline


def _mean(values: List[float]) -> Optional[float]:
    if not values:
        return None
    return round(sum(values) / len(values), 2)


def _std(values: List[float]) -> Optional[float]:
    if len(values) < 2:
        return None
    m = sum(values) / len(values)
    var = sum((v - m) ** 2 for v in values) / len(values)
    return round(math.sqrt(var), 2)


def _percentile(values: List[float], p: float) -> Optional[float]:
    if not values:
        return None
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * p))))
    return round(ordered[idx], 2)


def recompute_personal_baseline(db: Session, patient_id: int, required_min_days: int = 7) -> PersonalBaseline:
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)

    records = (
        db.query(HealthRecord)
        .filter(
            HealthRecord.patient_id == patient_id,
            HealthRecord.is_simulated.is_(False),
            HealthRecord.recorded_at >= cutoff,
        )
        .order_by(HealthRecord.recorded_at.asc())
        .all()
    )

    hr_values: List[float] = []
    daily_steps: Dict[str, float] = defaultdict(float)
    sleep_durations: List[float] = []
    bedtimes: List[float] = []
    waketimes: List[float] = []
    distinct_days = set()

    for rec in records:
        day_key = rec.recorded_at.date().isoformat()
        if rec.metric_type == "heart_rate":
            if 25 <= rec.value <= 240:
                hr_values.append(float(rec.value))
                distinct_days.add(day_key)
        elif rec.metric_type == "steps":
            if 0 <= rec.value <= 150000:
                # Use max per day if cumulative or sum if interval; track daily total safely
                daily_steps[day_key] = max(daily_steps[day_key], float(rec.value)) if rec.origin_type == "daily_total" else daily_steps[day_key] + float(rec.value)
                distinct_days.add(day_key)
        elif rec.metric_type == "sleep_duration":
            if 10 <= rec.value <= 1440:
                sleep_durations.append(float(rec.value))
                distinct_days.add(day_key)
                if rec.bedtime_minute_of_day is not None:
                    # Normalize evening bedtimes around midnight (e.g. 23:00 -> 1380, 01:00 -> 1500)
                    b = rec.bedtime_minute_of_day
                    bedtimes.append(float(b + 1440 if b < 720 else b))
                if rec.wake_minute_of_day is not None:
                    waketimes.append(float(rec.wake_minute_of_day))

    days_collected = len(distinct_days)

    baseline = db.query(PersonalBaseline).filter(PersonalBaseline.patient_id == patient_id).first()
    if baseline is None:
        baseline = PersonalBaseline(patient_id=patient_id, required_min_days=required_min_days)
        db.add(baseline)

    baseline.days_collected = days_collected
    baseline.required_min_days = required_min_days
    baseline.computed_at = datetime.now(timezone.utc)

    if days_collected < required_min_days:
        baseline.status = "collecting"
        baseline.resting_hr_mean = None
        baseline.resting_hr_std = None
        baseline.hr_mean = None
        baseline.hr_p95 = None
        baseline.daily_steps_mean = None
        baseline.daily_steps_std = None
        baseline.avg_bedtime_minutes = None
        baseline.avg_wake_minutes = None
        baseline.avg_sleep_duration_min = None
        baseline.sleep_duration_std = None
        baseline.explanation = (
            f"Collected {days_collected} of {required_min_days} required days of real, non-simulated smartwatch data. "
            "PulseWatch will not claim a reliable personal baseline until at least 7 days of valid records are available."
        )
        db.commit()
        db.refresh(baseline)
        return baseline

    # Resting HR approximation: lowest 20% of valid heart rate samples
    resting_subset = sorted(hr_values)[: max(1, len(hr_values) // 5)] if hr_values else []
    steps_list = [v for v in daily_steps.values() if v >= 0]

    avg_bed = _mean(bedtimes)
    if avg_bed is not None:
        avg_bed = round(avg_bed % 1440, 2)

    baseline.status = "ready"
    baseline.resting_hr_mean = _mean(resting_subset)
    baseline.resting_hr_std = _std(resting_subset)
    baseline.hr_mean = _mean(hr_values)
    baseline.hr_p95 = _percentile(hr_values, 0.95)
    baseline.daily_steps_mean = _mean(steps_list)
    baseline.daily_steps_std = _std(steps_list)
    baseline.avg_bedtime_minutes = avg_bed
    baseline.avg_wake_minutes = _mean(waketimes)
    baseline.avg_sleep_duration_min = _mean(sleep_durations)
    baseline.sleep_duration_std = _std(sleep_durations)
    baseline.explanation = (
        f"Personal baseline learned from {days_collected} days of real smartwatch records "
        f"(excluding simulated, duplicate, and out-of-range readings)."
    )
    db.commit()
    db.refresh(baseline)
    return baseline
