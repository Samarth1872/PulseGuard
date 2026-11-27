"""SQLAlchemy ORM models for PulseWatch."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    timezone_name: Mapped[str] = mapped_column(String(64), nullable=False, default="Asia/Kolkata")
    preferred_language: Mapped[str] = mapped_column(String(10), nullable=False, default="en")
    city: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    credentials: Mapped[Optional["AuthCredential"]] = relationship(
        back_populates="patient", uselist=False, cascade="all, delete-orphan"
    )
    health_profile: Mapped[Optional["PatientHealthProfile"]] = relationship(
        back_populates="patient", uselist=False, cascade="all, delete-orphan"
    )
    telegram_config: Mapped[Optional["TelegramConfig"]] = relationship(
        back_populates="patient", uselist=False, cascade="all, delete-orphan"
    )
    baseline: Mapped[Optional["PersonalBaseline"]] = relationship(
        back_populates="patient", uselist=False, cascade="all, delete-orphan"
    )


class AuthCredential(Base):
    __tablename__ = "auth_credentials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    patient: Mapped["Patient"] = relationship(back_populates="credentials")


class UserSession(Base):
    __tablename__ = "user_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    jti: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_name: Mapped[str] = mapped_column(String(120), nullable=False)
    manufacturer: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    source_package: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    origin_type: Mapped[str] = mapped_column(String(40), nullable=False, default="health_connect")
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_sync_status: Mapped[str] = mapped_column(String(40), nullable=False, default="pending")
    sync_interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class SyncHistory(Base):
    __tablename__ = "sync_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("devices.id", ondelete="SET NULL"), nullable=True
    )
    sync_source: Mapped[str] = mapped_column(String(80), nullable=False)
    records_received: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_inserted: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_deduplicated: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_rejected: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="success")
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class HealthRecord(Base):
    __tablename__ = "health_records"
    __table_args__ = (
        UniqueConstraint(
            "patient_id", "metric_type", "external_record_id", name="uq_patient_metric_external_id"
        ),
        Index(
            "ix_health_records_patient_metric_time",
            "patient_id",
            "metric_type",
            "is_simulated",
            "recorded_at",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    device_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("devices.id", ondelete="SET NULL"), nullable=True
    )
    metric_type: Mapped[str] = mapped_column(String(40), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(24), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    bedtime_minute_of_day: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    wake_minute_of_day: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    source_package: Mapped[str] = mapped_column(String(180), nullable=False)
    source_device: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    origin_type: Mapped[str] = mapped_column(String(40), nullable=False, default="health_connect")
    is_simulated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    external_record_id: Mapped[str] = mapped_column(String(180), nullable=False)
    metadata_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class PersonalBaseline(Base):
    __tablename__ = "personal_baselines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="collecting")
    days_collected: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    required_min_days: Mapped[int] = mapped_column(Integer, nullable=False, default=7)
    resting_hr_mean: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    resting_hr_std: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    hr_mean: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    hr_p95: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    daily_steps_mean: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    daily_steps_std: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_bedtime_minutes: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_wake_minutes: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_sleep_duration_min: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sleep_duration_std: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    explanation: Mapped[str] = mapped_column(Text, nullable=False, default="")
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    patient: Mapped["Patient"] = relationship(back_populates="baseline")


class Alert(Base):
    __tablename__ = "alerts"
    __table_args__ = (
        Index("ix_alerts_patient_unresolved_dedup", "patient_id", "is_resolved", "dedup_key"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    alert_type: Mapped[str] = mapped_column(String(60), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    observed_value: Mapped[str] = mapped_column(String(120), nullable=False)
    baseline_or_threshold: Mapped[str] = mapped_column(String(160), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_next_step: Mapped[str] = mapped_column(Text, nullable=False)
    metric_type: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    dedup_key: Mapped[str] = mapped_column(String(140), nullable=False)
    is_resolved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    acknowledged_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    caretaker_notified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    caretaker_notification_status: Mapped[str] = mapped_column(String(120), nullable=False, default="not_sent")
    ai_rewritten_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class EmergencyContact(Base):
    __tablename__ = "emergency_contacts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    relationship_label: Mapped[str] = mapped_column(String(80), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(40), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class SOSEvent(Base):
    __tablename__ = "sos_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    source: Mapped[str] = mapped_column(String(40), nullable=False, default="web_dashboard")
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    telegram_sent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    telegram_status: Mapped[str] = mapped_column(String(200), nullable=False, default="not_configured")


class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(40), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    timezone_name: Mapped[str] = mapped_column(String(64), nullable=False, default="Asia/Kolkata")
    reminder_minutes_before: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    recurrence: Mapped[str] = mapped_column(String(30), nullable=False, default="none")
    completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)


class PatientHealthProfile(Base):
    __tablename__ = "patient_health_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    has_asthma: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_heart_condition: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    heart_condition_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    asthma_action_plan: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    clinician_hr_high_bpm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    clinician_hr_low_bpm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    clinician_min_daily_steps: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    clinician_sleep_deviation_min: Mapped[int] = mapped_column(Integer, nullable=False, default=90)
    clinician_stale_data_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=24)
    monitoring_reminders_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    patient: Mapped["Patient"] = relationship(back_populates="health_profile")


class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    condition_type: Mapped[str] = mapped_column(String(30), nullable=False)
    symptom_name: Mapped[str] = mapped_column(String(120), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    wheezing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    coughing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    breathlessness: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    chest_discomfort: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    dizziness: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    palpitations: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    triggers_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    weather_temp_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    weather_humidity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    weather_condition: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class InhalerLog(Base):
    __tablename__ = "inhaler_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    inhaler_type: Mapped[str] = mapped_column(String(80), nullable=False)
    puffs: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    reason: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)


class TelegramConfig(Base):
    __tablename__ = "telegram_configs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    caretaker_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    chat_id: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notify_on_high_hr: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    notify_on_irregular_sleep: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    notify_on_sos: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    notify_on_sync_stale: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notify_on_pattern_alerts: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    patient: Mapped["Patient"] = relationship(back_populates="telegram_config")


class SimulationEvent(Base):
    __tablename__ = "simulation_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_label: Mapped[str] = mapped_column(String(80), nullable=False, default="ESP32-Sim-01")
    simulated_hr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    simulated_steps: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    wearing_status: Mapped[str] = mapped_column(String(30), nullable=False, default="wearing")
    sos_pressed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    led_state: Mapped[str] = mapped_column(String(30), nullable=False, default="green")
    buzzer_state: Mapped[str] = mapped_column(String(30), nullable=False, default="off")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
