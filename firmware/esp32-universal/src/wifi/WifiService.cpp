#include "wifi/WifiService.h"

namespace SmartVerse {

void WifiService::begin(const AppConfig& config) {
  config_ = config;
  WiFi.mode(WIFI_STA);
}

bool WifiService::connect() {
  if (config_.wifiSsid.isEmpty()) {
    Serial.println("Wi-Fi SSID is not configured");
    return false;
  }

  Serial.printf("Connecting Wi-Fi: %s\n", config_.wifiSsid.c_str());
  WiFi.begin(config_.wifiSsid.c_str(), config_.wifiPassword.c_str());

  const uint32_t startedAt = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - startedAt < 15000) {
    delay(250);
    Serial.print(".");
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("Wi-Fi connected: %s\n", WiFi.localIP().toString().c_str());
    return true;
  }

  Serial.println("Wi-Fi connection failed");
  return false;
}

void WifiService::loop() {
  if (isConnected() || config_.wifiSsid.isEmpty()) {
    return;
  }

  const uint32_t now = millis();
  if (now - lastReconnectAttemptMs_ > 30000) {
    lastReconnectAttemptMs_ = now;
    connect();
  }
}

bool WifiService::isConnected() const {
  return WiFi.status() == WL_CONNECTED;
}

}  // namespace SmartVerse
