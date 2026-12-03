//FINAL ESP32 MICROCONTROLLER

#include <WiFi.h>
#include <WebServer.h>

// Wi-Fi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Relay pins
const int relayPins[3] = {2, 4, 5};  // Example pins: D2, D4, D5
bool relayStates[3] = {false, false, false};

WebServer server(80);

void controlRelay(int relayIndex, bool turnOn) {
  if (relayIndex < 0 || relayIndex >= 3) return;
  relayStates[relayIndex] = turnOn;
  digitalWrite(relayPins[relayIndex], turnOn ? LOW : HIGH); // Active LOW
  Serial.printf("Relay %d turned %s\n", relayIndex + 1, turnOn ? "ON" : "OFF");
}

void handleRelayOn() {
  int index = server.arg("id").toInt();
  controlRelay(index, true);
  server.send(200, "text/plain", "Relay ON");
}

void handleRelayOff() {
  int index = server.arg("id").toInt();
  controlRelay(index, false);
  server.send(200, "text/plain", "Relay OFF");
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; ++i) {
    pinMode(relayPins[i], OUTPUT);
    digitalWrite(relayPins[i], HIGH); // OFF by default
  }

  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nConnected! IP address:");
  Serial.println(WiFi.localIP());

  server.on("/relay_on", handleRelayOn);
  server.on("/relay_off", handleRelayOff);
  server.begin();
  Serial.println("Web server started");
}

void loop() {
  server.handleClient();
}
