"""Pydantic v2 request and response schemas for PulseWatch."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


SUPPORTED_LANGUAGES = Literal["en", "kn", "hi", "mr"]
METRIC_TYPES = Literal["heart_rate", "steps", "sleep_duration", "spo2"]


# --- Auth ---
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    display_name: Optional[str] = Field(default=None, max_length=100)
    age: Optional[int] = Field(default=None, ge=1, le=120)
    phone: Optional[str] = Field(default=None, max_length=40)
    timezone_name: str = Field(default="Asia/Kolkata", max_length=64)
    preferred_language: SUPPORTED_LANGUAGES = "en"
    city: Optional[str] = Field(default=None, max_length=120)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    display_name: str
    age: Optional[int] = None
    phone: Optional[str] = None
    timezone_name: str
    preferred_language: str
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: datetime
    updated_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    patient: PatientOut


class PatientProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    age: Optional[int] = Field(default=None, ge=1, le=120)
    phone: Optional[str] = Field(default=None, max_length=40)
    timezone_name: Optional[str] = Field(default=None, max_length=64)
    preferred_language: Optional[SUPPORTED_LANGUAGES] = None
    city: Optional[str] = Field(default=None, max_length=120)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


# --- Health Ingestion & History ---
class HealthRecordIn(BaseModel):
    metric_type: METRIC_TYPES
    value: float
    unit: str = Field(min_length=1, max_length=24)
    recorded_at: datetime
    end_time: Optional[datetime] = None
    bedtime_minute_of_day: Optional[int] = Field(default=None, ge=0, le=1439)
    wake_minute_of_day: Optional[int] = Field(default=None, ge=0, le=1439)
    source_package: str = Field(min_length=1, max_length=180)
    source_device: Optional[str] = Field(default=None, max_length=120)
    origin_type: str = Field(default="health_connect", max_length=40)
    is_simulated: bool = False
    external_record_id: Optional[str] = Field(default=None, max_length=180)
    metadata: Optional[Dict[str, Any]] = None


class HealthIngestRequest(BaseModel):
    device_name: str = Field(default="Fire-Boltt Ninja 2", max_length=120)
    manufacturer: Optional[str] = Field(default="Fire-Boltt", max_length=120)
    model: Optional[str] = Field(default="Ninja 2", max_length=120)
    source_package: str = Field(default="com.google.android.apps.fitness", max_length=180)
    origin_type: str = Field(default="health_connect", max_length=40)
    records: List[HealthRecordIn] = Field(default_factory=list, max_length=2000)


class HealthIngestResponse(BaseModel):
    records_received: int
    records_inserted: int
    records_deduplicated: int
    records_rejected: int
    rejected_reasons: List[str] = Field(default_factory=list)
    alerts_triggered: int = 0
    last_sync_at: datetime


class HealthRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    metric_type: str
    value: float
    unit: str
    recorded_at: datetime
    end_time: Optional[datetime] = None
    bedtime_minute_of_day: Optional[int] = None
    wake_minute_of_day: Optional[int] = None
    source_package: str
    source_device: Optional[str] = None
    origin_type: str
    is_simulated: bool
    external_record_id: str


class LatestMetricCard(BaseModel):
    available: bool
    value: Optional[float] = None
    unit: Optional[str] = None
    recorded_at: Optional[datetime] = None
    source_package: Optional[str] = None
    source_device: Optional[str] = None
    origin_type: Optional[str] = None
    note: Optional[str] = None


class LatestHealthResponse(BaseModel):
    heart_rate: LatestMetricCard
    steps_today: LatestMetricCard
    sleep_last: LatestMetricCard
    spo2: LatestMetricCard
    wearing_status: LatestMetricCard
    last_sync_at: Optional[datetime] = None
    is_data_stale: bool = True


# --- Device & Sync ---
class DeviceSyncRequest(BaseModel):
    device_name: str = Field(default="Fire-Boltt Ninja 2", max_length=120)
    manufacturer: Optional[str] = Field(default="Fire-Boltt", max_length=120)
    model: Optional[str] = Field(default="Ninja 2", max_length=120)
    source_package: Optional[str] = Field(default="com.google.android.apps.fitness", max_length=180)
    origin_type: str = Field(default="health_connect", max_length=40)
    sync_interval_minutes: int = Field(default=15, ge=5, le=1440)
    status: str = Field(default="success", max_length=40)
    error_message: Optional[str] = None


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_name: str
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    source_package: Optional[str] = None
    origin_type: str
    last_sync_at: Optional[datetime] = None
    last_sync_status: str
    sync_interval_minutes: int


class SyncHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sync_source: str
    records_received: int
    records_inserted: int
    records_deduplicated: int
    records_rejected: int
    status: str
    error_message: Optional[str] = None
    synced_at: datetime


class DeviceStatusResponse(BaseModel):
    devices: List[DeviceOut]
    recent_syncs: List[SyncHistoryOut]
    last_sync_at: Optional[datetime] = None
    is_stale: bool


# --- Baseline ---
class BaselineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status: str
    days_collected: int
    required_min_days: int
    resting_hr_mean: Optional[float] = None
    resting_hr_std: Optional[float] = None
    hr_mean: Optional[float] = None
    hr_p95: Optional[float] = None
    daily_steps_mean: Optional[float] = None
    daily_steps_std: Optional[float] = None
    avg_bedtime_minutes: Optional[float] = None
    avg_wake_minutes: Optional[float] = None
    avg_sleep_duration_min: Optional[float] = None
    sleep_duration_std: Optional[float] = None
    explanation: str
    computed_at: datetime


# --- Alerts ---
class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    alert_type: str
    severity: str
    title: str
    observed_value: str
    baseline_or_threshold: str
    reason: str
    recommended_next_step: str
    metric_type: Optional[str] = None
    is_resolved: bool
    acknowledged_at: Optional[datetime] = None
    caretaker_notified: bool
    caretaker_notification_status: str
    ai_rewritten_message: Optional[str] = None
    created_at: datetime


# --- Calendar ---
class CalendarEventIn(BaseModel):
    event_type: Literal["medication", "appointment", "checkin", "sleep", "followup", "other"] = "checkin"
    title: str = Field(min_length=1, max_length=160)
    description: Optional[str] = None
    start_at: datetime
    end_at: Optional[datetime] = None
    timezone_name: str = Field(default="Asia/Kolkata", max_length=64)
    reminder_minutes_before: int = Field(default=15, ge=0, le=10080)
    recurrence: Literal["none", "daily", "weekly", "monthly"] = "none"
    completed: bool = False


class CalendarEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_type: str
    title: str
    description: Optional[str] = None
    start_at: datetime
    end_at: Optional[datetime] = None
    timezone_name: str
    reminder_minutes_before: int
    recurrence: str
    completed: bool
    created_at: datetime
    updated_at: datetime


# --- Emergency & SOS ---
class EmergencyContactIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    relationship_label: str = Field(min_length=1, max_length=80)
    phone_number: str = Field(min_length=5, max_length=40)
    is_primary: bool = False


class EmergencyContactOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    relationship_label: str
    phone_number: str
    is_primary: bool
    created_at: datetime


class SOSRequest(BaseModel):
    source: str = Field(default="web_dashboard", max_length=40)
    note: Optional[str] = Field(default=None, max_length=500)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class SOSEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    triggered_at: datetime
    source: str
    note: Optional[str] = None
    telegram_sent: bool
    telegram_status: str


# --- Conditions, Symptoms & Inhaler ---
class HealthProfileUpdate(BaseModel):
    has_asthma: Optional[bool] = None
    has_heart_condition: Optional[bool] = None
    heart_condition_notes: Optional[str] = None
    asthma_action_plan: Optional[str] = None
    clinician_hr_high_bpm: Optional[float] = Field(default=None, ge=60, le=220)
    clinician_hr_low_bpm: Optional[float] = Field(default=None, ge=30, le=100)
    clinician_min_daily_steps: Optional[int] = Field(default=None, ge=100, le=50000)
    clinician_sleep_deviation_min: Optional[int] = Field(default=None, ge=30, le=360)
    clinician_stale_data_hours: Optional[int] = Field(default=None, ge=1, le=168)
    monitoring_reminders: Optional[List[str]] = None


class HealthProfileOut(BaseModel):
    has_asthma: bool
    has_heart_condition: bool
    heart_condition_notes: Optional[str] = None
    asthma_action_plan: Optional[str] = None
    clinician_hr_high_bpm: Optional[float] = None
    clinician_hr_low_bpm: Optional[float] = None
    clinician_min_daily_steps: Optional[int] = None
    clinician_sleep_deviation_min: int
    clinician_stale_data_hours: int
    monitoring_reminders: List[str] = Field(default_factory=list)
    updated_at: datetime


class SymptomLogIn(BaseModel):
    condition_type: Literal["asthma", "heart", "general"] = "general"
    symptom_name: str = Field(min_length=1, max_length=120)
    severity: Literal["mild", "moderate", "severe"] = "mild"
    wheezing: bool = False
    coughing: bool = False
    breathlessness: bool = False
    chest_discomfort: bool = False
    dizziness: bool = False
    palpitations: bool = False
    triggers: List[str] = Field(default_factory=list)
    weather_temp_c: Optional[float] = None
    weather_humidity: Optional[float] = None
    weather_condition: Optional[str] = None
    notes: Optional[str] = None
    recorded_at: Optional[datetime] = None


class SymptomLogOut(BaseModel):
    id: int
    condition_type: str
    symptom_name: str
    severity: str
    wheezing: bool
    coughing: bool
    breathlessness: bool
    chest_discomfort: bool
    dizziness: bool
    palpitations: bool
    triggers: List[str] = Field(default_factory=list)
    weather_temp_c: Optional[float] = None
    weather_humidity: Optional[float] = None
    weather_condition: Optional[str] = None
    notes: Optional[str] = None
    recorded_at: datetime
    emergency_guidance: Optional[str] = None


class InhalerLogIn(BaseModel):
    inhaler_type: str = Field(min_length=1, max_length=80)
    puffs: int = Field(default=1, ge=1, le=20)
    reason: Optional[str] = Field(default=None, max_length=160)
    notes: Optional[str] = None
    recorded_at: Optional[datetime] = None


class InhalerLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inhaler_type: str
    puffs: int
    reason: Optional[str] = None
    notes: Optional[str] = None
    recorded_at: datetime


# --- Telegram, Weather, Simulation ---
class TelegramConfigUpdate(BaseModel):
    caretaker_name: Optional[str] = Field(default=None, max_length=120)
    chat_id: Optional[str] = Field(default=None, max_length=80)
    enabled: Optional[bool] = None
    notify_on_high_hr: Optional[bool] = None
    notify_on_irregular_sleep: Optional[bool] = None
    notify_on_sos: Optional[bool] = None
    notify_on_sync_stale: Optional[bool] = None
    notify_on_pattern_alerts: Optional[bool] = None


class TelegramConfigOut(BaseModel):
    caretaker_name: Optional[str] = None
    chat_id: Optional[str] = None
    enabled: bool
    notify_on_high_hr: bool
    notify_on_irregular_sleep: bool
    notify_on_sos: bool
    notify_on_sync_stale: bool
    notify_on_pattern_alerts: bool
    bot_configured: bool


class SimulationEventIn(BaseModel):
    device_label: str = Field(default="ESP32-Sim-01", max_length=80)
    simulated_hr: Optional[float] = Field(default=None, ge=25, le=240)
    simulated_steps: Optional[int] = Field(default=None, ge=0, le=200000)
    wearing_status: Literal["wearing", "removed", "unknown"] = "wearing"
    sos_pressed: bool = False
    notes: Optional[str] = None


class SimulationEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_label: str
    simulated_hr: Optional[float] = None
    simulated_steps: Optional[int] = None
    wearing_status: str
    sos_pressed: bool
    led_state: str
    buzzer_state: str
    notes: Optional[str] = None
    recorded_at: datetime
    is_simulated: bool = True
