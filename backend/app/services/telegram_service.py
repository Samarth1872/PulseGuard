"""Telegram Bot API caretaker notification service."""

from typing import Optional, Tuple

import httpx

from app.config import settings
from app.models import Patient, TelegramConfig


def send_telegram_message(chat_id: str, text: str) -> Tuple[bool, str]:
    token = (settings.TELEGRAM_BOT_TOKEN or "").strip()
    if not token:
        return False, "Telegram bot token is not configured on the server."
    if not chat_id or not chat_id.strip():
        return False, "Caretaker Telegram chat_id is not configured."

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(
                url,
                json={
                    "chat_id": chat_id.strip(),
                    "text": text,
                },
            )
        if resp.status_code == 200:
            data = resp.json()
            if data.get("ok"):
                return True, "Delivered via Telegram."
            return False, f"Telegram API rejected message: {data.get('description', 'unknown error')}"
        return False, f"Telegram API HTTP {resp.status_code}"
    except httpx.HTTPError as exc:
        return False, f"Telegram network error: {exc}"


def notify_caretaker_for_alert(
    patient: Patient,
    config: Optional[TelegramConfig],
    alert_type: str,
    title: str,
    observed_value: str,
    reason: str,
    recommended_next_step: str,
    timestamp_str: str,
) -> Tuple[bool, str]:
    if config is None or not config.enabled:
        return False, "Caretaker Telegram notifications are disabled."

    should_send = False
    if alert_type == "elevated_heart_rate" and config.notify_on_high_hr:
        should_send = True
    elif alert_type == "irregular_sleep" and config.notify_on_irregular_sleep:
        should_send = True
    elif alert_type == "stale_data" and config.notify_on_sync_stale:
        should_send = True
    elif config.notify_on_pattern_alerts:
        should_send = True

    if not should_send:
        return False, "Notification skipped by patient alert preferences."

    if not config.chat_id:
        return False, "Caretaker chat_id is missing."

    message = (
        f"PulseWatch Early-Warning Notice\n"
        f"Patient: {patient.display_name} (ID #{patient.id})\n"
        f"Alert: {title}\n"
        f"Observed: {observed_value}\n"
        f"Reason: {reason}\n"
        f"Time: {timestamp_str}\n"
        f"Suggested Next Step: {recommended_next_step}\n"
        f"Note: PulseWatch is an early-warning prototype, not a diagnostic tool."
    )
    return send_telegram_message(config.chat_id, message)
