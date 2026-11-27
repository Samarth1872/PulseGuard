"""PulseWatch FastAPI Application Entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import (
    alerts,
    auth,
    baseline,
    calendar,
    conditions,
    device,
    emergency,
    health,
    integrations,
    patient,
)

# Ensure tables exist when running with a fresh SQLite/PostgreSQL database;
# Alembic migrations are also provided for schema management.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="PulseWatch Patient-Only Wearable Monitoring and Early-Warning API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(patient.router)
app.include_router(health.router)
app.include_router(device.router)
app.include_router(baseline.router)
app.include_router(alerts.router)
app.include_router(calendar.router)
app.include_router(emergency.router)
app.include_router(conditions.router)
app.include_router(integrations.router)


@app.get("/api/healthcheck")
def healthcheck():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
    }
