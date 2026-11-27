# PulseWatch — Personalized Wearable-Based Patient Monitoring & Early Warning System

> **Medical Disclaimer:** PulseWatch is an early-warning wellness prototype, **not** a clinically validated diagnostic tool or a replacement for emergency medical services. It never diagnoses diseases, never changes prescribed medication, and never fabricates missing smartwatch readings.

## Architecture & Data Flow

```text
Fire-Boltt Ninja 2 → Da Fit → Google Fit → Health Connect
  → PulseWatch Android App (Kotlin + Jetpack Compose + WorkManager)
  → FastAPI Backend (REST API + SQLAlchemy + SQLite/PostgreSQL)
  → React + Vite Patient-Only Web Dashboard (Tailwind CSS + Recharts)
  → Telegram Bot API (Caretaker Notifications & SOS)
```

## Project Structure

- `backend/` — FastAPI backend, SQLAlchemy ORM models, Alembic migrations, rule-based baseline & pattern detection, Telegram/Weather/AI-rewriter services, and `pytest` suite.
- `frontend/` — Brand-new React + Vite + Tailwind + Recharts **patient-only** web dashboard (all 15 sections, 4-language UI & Web Speech voice assistant).
- `android/` — Kotlin + Jetpack Compose + AndroidX Health Connect + WorkManager sync bridge.
- `hardware/esp32_pulsewatch_sim/` — ESP32 simulation sketch (isolated from real smartwatch data).
- `sample_data/` — Clearly labeled CSV test datasets (`heart_rate_test.csv`, `steps_test.csv`, `sleep_test.csv`, `spo2_test.csv`).

---

## 1. Backend Setup & Run

```powershell
cd backend
copy .env.example .env
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API docs: `http://127.0.0.1:8000/docs`
- Healthcheck: `http://127.0.0.1:8000/api/healthcheck`
- PostgreSQL deployment: set `DATABASE_URL=postgresql+psycopg://user:password@host:5432/pulsewatch` in `.env` and run `alembic upgrade head`.

### Run Backend Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 2. Patient Web Dashboard Setup & Run

```powershell
cd frontend
npm install
npm run dev
```

- Open `http://localhost:5173` in your browser.
- Vite proxies `/api/*` requests to `http://127.0.0.1:8000`.
- Production build: `npm run build` (outputs to `frontend/dist/`).

---

## 3. Android Health Connect App Setup

1. Open `android/` in **Android Studio** (Ladybug or newer, JDK 17).
2. Connect an Android 9+ phone with **Health Connect**, **Google Fit**, and **Da Fit** installed and paired to **Fire-Boltt Ninja 2**.
3. Set the Backend URL in the app (e.g. `http://<YOUR_PC_LAN_IP>:8000` for a physical phone, or `http://10.0.2.2:8000` for an emulator).
4. Grant Health Connect permissions, sign in with your PulseWatch patient account, and tap **Manual Sync Now**. WorkManager schedules periodic 15-minute background syncs.

---

## 4. Telegram Caretaker Notifications

1. Create a bot via `@BotFather` on Telegram and copy the bot token.
2. Put `TELEGRAM_BOT_TOKEN=<your-token>` in `backend/.env` (never in frontend code).
3. In the Patient Web Dashboard → **Patient Profile** → **Telegram Caretaker Notifications**, enter the caretaker's Telegram `chat_id`, enable desired alerts, and click **Send Test**.

---

## 5. Hackathon Demonstration Guide

1. **Register & Login** on the patient web dashboard (`http://localhost:5173`).
2. **Real Smartwatch Sync**: Open the Android app, tap **Manual Sync Now** to push real Fire-Boltt Ninja 2 heart-rate and step records from Health Connect. Refresh the web dashboard to show real metrics and source metadata (`com.google.android.apps.healthdata` / `Fire-Boltt Ninja 2`), while unavailable metrics (e.g. SpO2/wearing status) honestly display **Not available**.
3. **Multilingual Voice Assistant**: Switch between **English, Kannada, Hindi, and Marathi** and click **Talk to PulseWatch** to hear the spoken health summary (or view the text fallback).
4. **Asthma / Heart Support & Weather**: Enable Asthma or Heart Condition, view live Open-Meteo weather context, and log a symptom.
5. **Emergency SOS**: Trigger **SOS Emergency** (with confirmation) to record the event and deliver a Telegram alert to the caretaker.
6. **CSV Test Import & ESP32 Simulation**: Demonstrate CSV test import (`sample_data/`) and ESP32 simulation in **Device & Sync**, showing that simulated events never contaminate real personal baseline learning.
