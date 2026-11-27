"""Environmental weather context service using Open-Meteo (no API key required)."""

from typing import Any, Dict, Optional

import httpx

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    80: "Rain showers",
    95: "Thunderstorm",
}


def geocode_city(city: str) -> Optional[Dict[str, Any]]:
    if not city or not city.strip():
        return None
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city.strip(), "count": 1, "language": "en", "format": "json"},
            )
        if resp.status_code == 200:
            results = resp.json().get("results") or []
            if results:
                first = results[0]
                return {
                    "name": first.get("name"),
                    "country": first.get("country"),
                    "latitude": first.get("latitude"),
                    "longitude": first.get("longitude"),
                }
    except httpx.HTTPError:
        return None
    return None


def fetch_current_weather(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    city: Optional[str] = None,
) -> Dict[str, Any]:
    resolved_city = city
    lat = latitude
    lon = longitude

    if (lat is None or lon is None) and city:
        geo = geocode_city(city)
        if geo:
            lat = geo["latitude"]
            lon = geo["longitude"]
            resolved_city = f"{geo['name']}, {geo.get('country', '')}".strip(", ")

    if lat is None or lon is None:
        return {
            "available": False,
            "location": city or "Not set",
            "temperature_c": None,
            "humidity_percent": None,
            "condition": "Location not configured",
            "environmental_note": "Allow browser location or enter a city in your profile to view local weather context.",
        }

    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                    "timezone": "auto",
                },
            )
        if resp.status_code == 200:
            current = resp.json().get("current") or {}
            temp = current.get("temperature_2m")
            humidity = current.get("relative_humidity_2m")
            code = current.get("weather_code")
            wind = current.get("wind_speed_10m")
            condition = WMO_CODES.get(code, "Mixed conditions")

            notes = []
            if humidity is not None and humidity >= 75:
                notes.append("High humidity can feel heavy during breathing exertion.")
            elif humidity is not None and humidity <= 30:
                notes.append("Dry air can irritate sensitive airways.")
            if temp is not None and temp <= 15:
                notes.append("Cool air may be noticeable for sensitive airways.")
            if not notes:
                notes.append("Environmental context is informational only and does not diagnose symptom causes.")

            return {
                "available": True,
                "location": resolved_city or f"{lat:.2f}, {lon:.2f}",
                "latitude": lat,
                "longitude": lon,
                "temperature_c": temp,
                "humidity_percent": humidity,
                "wind_speed_kmh": wind,
                "condition": condition,
                "environmental_note": " ".join(notes),
            }
    except httpx.HTTPError as exc:
        return {
            "available": False,
            "location": resolved_city or "Unknown",
            "temperature_c": None,
            "humidity_percent": None,
            "condition": "Weather service unreachable",
            "environmental_note": f"Could not reach weather service: {exc}",
        }

    return {
        "available": False,
        "location": resolved_city or "Unknown",
        "temperature_c": None,
        "humidity_percent": None,
        "condition": "Unavailable",
        "environmental_note": "Weather data is currently unavailable.",
    }
