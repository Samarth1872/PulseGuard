"""Authentication endpoints: register, login, logout."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    AuthCredential,
    Patient,
    PatientHealthProfile,
    PersonalBaseline,
    TelegramConfig,
    UserSession,
)
from app.schemas import AuthResponse, LoginRequest, PatientOut, RegisterRequest
from app.security import (
    create_access_token,
    get_current_patient,
    get_current_token_jti,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_patient(payload: RegisterRequest, db: Session = Depends(get_db)):
    normalized_email = payload.email.strip().lower()
    existing = db.query(Patient).filter(Patient.email == normalized_email).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    patient = Patient(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        display_name=(payload.display_name or payload.full_name).strip(),
        age=payload.age,
        phone=payload.phone,
        timezone_name=payload.timezone_name,
        preferred_language=payload.preferred_language,
        city=payload.city,
    )
    db.add(patient)
    db.flush()

    db.add(AuthCredential(patient_id=patient.id, password_hash=hash_password(payload.password)))
    db.add(PatientHealthProfile(patient_id=patient.id))
    db.add(TelegramConfig(patient_id=patient.id))
    db.add(
        PersonalBaseline(
            patient_id=patient.id,
            status="collecting",
            days_collected=0,
            required_min_days=7,
            explanation="Baseline collection has started. At least 7 days of real smartwatch records are required.",
        )
    )

    token, jti, expires_at = create_access_token(patient.id)
    db.add(UserSession(patient_id=patient.id, jti=jti, expires_at=expires_at))
    db.commit()
    db.refresh(patient)

    return AuthResponse(
        access_token=token,
        expires_at=expires_at,
        patient=PatientOut.model_validate(patient),
    )


@router.post("/login", response_model=AuthResponse)
def login_patient(payload: LoginRequest, db: Session = Depends(get_db)):
    normalized_email = payload.email.strip().lower()
    patient = db.query(Patient).filter(Patient.email == normalized_email).first()
    if patient is None or patient.credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not verify_password(payload.password, patient.credentials.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token, jti, expires_at = create_access_token(patient.id)
    db.add(UserSession(patient_id=patient.id, jti=jti, expires_at=expires_at))
    db.commit()

    return AuthResponse(
        access_token=token,
        expires_at=expires_at,
        patient=PatientOut.model_validate(patient),
    )


@router.post("/logout")
def logout_patient(
    patient: Patient = Depends(get_current_patient),
    jti: str = Depends(get_current_token_jti),
    db: Session = Depends(get_db),
):
    session = (
        db.query(UserSession)
        .filter(UserSession.jti == jti, UserSession.patient_id == patient.id)
        .first()
    )
    if session is not None and session.revoked_at is None:
        session.revoked_at = datetime.now(timezone.utc)
        db.commit()
    return {"message": "Logged out successfully."}
