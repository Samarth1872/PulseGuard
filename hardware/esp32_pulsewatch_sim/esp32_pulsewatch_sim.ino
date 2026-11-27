/*
 * PulseWatch ESP32 Hardware Simulation Sketch (Demo Only)
 *
 * Clearly isolated from real Fire-Boltt Ninja 2 / Health Connect records.
 * Demonstrates:
 *  - Simulated heart rate & step input
 *  - Wearable removal event (button/switch)
 *  - Hardware SOS button
 *  - LED & Buzzer local alert feedback
 *  - Posting simulation events to POST /api/integrations/simulation
 */

#include <WiFi.h>
#include <HTTPClient.h>

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* BACKEND_URL = "http://192.168.1.10:8000/api/integrations/simulation";
const char* PATIENT_JWT = "PASTE_PATIENT_BEARER_TOKEN";

const int PIN_SOS_BTN = 14;
const int PIN_WEAR_SWITCH = 27;
const int PIN_LED_ALERT = 2;
const int PIN_BUZZER = 26;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_SOS_BTN, INPUT_PULLUP);
  pinMode(PIN_WEAR_SWITCH, INPUT_PULLUP);
  pinMode(PIN_LED_ALERT, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected to WiFi!");
}

void sendSimulationEvent(float hr, int steps, const char* wearing, bool sosPressed) {
  if (WiFi.status() != WL_CONNECTED) return;

  HTTPClient http;
  http.begin(BACKEND_URL);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("Authorization", String("Bearer ") + PATIENT_JWT);

  String payload = String("{") +
    "\"device_label\":\"ESP32-Sim-01\"," +
    "\"simulated_hr\":" + String(hr, 1) + "," +
    "\"simulated_steps\":" + String(steps) + "," +
    "\"wearing_status\":\"" + wearing + "\"," +
    "\"sos_pressed\":" + (sosPressed ? "true" : "false") + "," +
    "\"notes\":\"ESP32 hardware simulation demo\"" +
    "}";

  int code = http.POST(payload);
  Serial.printf("[ESP32 SIM] HTTP %d -> %s\n", code, payload.c_str());
  http.end();
}

void loop() {
  bool sosPressed = (digitalRead(PIN_SOS_BTN) == LOW);
  bool removed = (digitalRead(PIN_WEAR_SWITCH) == HIGH);

  float simHr = sosPressed ? 128.0 : 78.0;
  int simSteps = 1250;
  const char* wearing = removed ? "removed" : "wearing";

  if (sosPressed || removed || simHr > 115.0) {
    digitalWrite(PIN_LED_ALERT, HIGH);
    digitalWrite(PIN_BUZZER, sosPressed ? HIGH : LOW);
  } else {
    digitalWrite(PIN_LED_ALERT, LOW);
    digitalWrite(PIN_BUZZER, LOW);
  }

  sendSimulationEvent(simHr, simSteps, wearing, sosPressed);
  delay(10000);
}
