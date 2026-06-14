#include "bootstrap/DeviceBootstrapService.h"

#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <WiFiClient.h>
#include <WiFiClientSecure.h>

namespace SmartVerse {

bool DeviceBootstrapService::bootstrapIfNeeded(DeviceIdentity& identity, const AppConfig& config, LocalConfigStore& store) {
  if (identity.hasCloudCredentials()) {
    return true;
  }

  Serial.println("Device has no cloud credentials; starting bootstrap");
  if (!requestBootstrap(identity, config)) {
    Serial.println("Device bootstrap failed");
    return false;
  }

  return store.saveIdentity(identity);
}

bool DeviceBootstrapService::requestBootstrap(DeviceIdentity& identity, const AppConfig& config) {
  HTTPClient http;
  const String url = config.apiBaseUrl + "/device-registration/bootstrap";

  WiFiClient plainClient;
  WiFiClientSecure secureClient;
  secureClient.setInsecure();

  const bool started = url.startsWith("https://")
      ? http.begin(secureClient, url)
      : http.begin(plainClient, url);
  if (!started) {
    return false;
  }

  JsonDocument request;
  request["device_uid"] = identity.deviceUid;
  request["serial_number"] = identity.serialNumber;
  request["board_type"] = identity.boardType;
  request["firmware_version"] = identity.firmwareVersion;
  request["hardware_revision"] = identity.hardwareRevision;

  String body;
  serializeJson(request, body);

  http.addHeader("Content-Type", "application/json");
  const int statusCode = http.POST(body);
  if (statusCode < 200 || statusCode >= 300) {
    Serial.printf("Bootstrap HTTP failed: %d\n", statusCode);
    http.end();
    return false;
  }

  const String response = http.getString();
  http.end();

  JsonDocument doc;
  DeserializationError error = deserializeJson(doc, response);
  if (error) {
    Serial.printf("Bootstrap response parse error: %s\n", error.c_str());
    return false;
  }

  identity.mqttUsername = doc["mqtt_username"] | "";
  identity.mqttPassword = doc["mqtt_password"] | "";
  identity.mqttClientId = doc["mqtt_client_id"] | "";
  identity.topicPrefix = doc["topic_prefix"] | "";

  return identity.hasCloudCredentials();
}

}  // namespace SmartVerse
