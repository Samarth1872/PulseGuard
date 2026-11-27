"""Optional 'God Father AI' plain-language alert rewriter hook.

Safety boundaries:
- Never decides medical severity, never diagnoses, never alters thresholds,
  never decides whether an emergency exists, and never recommends medication.
- Only optionally rewrites an already-determined alert summary into simpler prose
  when explicit API URL and credentials are configured.
"""

from typing import Optional

import httpx

from app.config import settings


def maybe_rewrite_alert_message(
    title: str,
    observed_value: str,
    reason: str,
    recommended_next_step: str,
) -> Optional[str]:
    if (
        not settings.GODFATHER_AI_ENABLED
        or not settings.GODFATHER_AI_API_URL.strip()
        or not settings.GODFATHER_AI_API_KEY.strip()
    ):
        return None

    prompt = (
        "Rewrite this non-diagnostic wellness alert into 2 simple, calm sentences for a patient. "
        "Do not diagnose or recommend medication.\n"
        f"Title: {title}\nObserved: {observed_value}\nReason: {reason}\nNext step: {recommended_next_step}"
    )
    try:
        with httpx.Client(timeout=6.0) as client:
            resp = client.post(
                settings.GODFATHER_AI_API_URL.strip(),
                headers={"Authorization": f"Bearer {settings.GODFATHER_AI_API_KEY.strip()}"},
                json={"prompt": prompt},
            )
        if resp.status_code == 200:
            data = resp.json()
            text = data.get("text") or data.get("message") or data.get("output")
            if isinstance(text, str) and text.strip():
                return text.strip()[:600]
    except httpx.HTTPError:
        return None
    return None
