#include "mqtt/MqttService.h"

#include <ArduinoJson.h>

#include "mqtt/MqttTopics.h"

namespace SmartVerse {

void MqttService::begin(const AppConfig& config, const DeviceIdentity& identity) {
  config_ = config;
  identity_ = identity;

  if (config_.mqttTlsEnabled) {
    secureClient_.setInsecure();
    mqttClient_.setClient(secureClient_);
  } else {
    mqttClient_.setClient(plainClient_);
  }

  mqttClient_.setServer(config_.mqttHost.c_str(), config_.mqttPort);
  mqttClient_.setBufferSize(4096);
  mqttClient_.setCallback([this](char* topic, uint8_t* payload, unsigned int length) {
    onMessage(topic, payload, length);
  });
}

void MqttService::setMessageHandler(MqttMessageHandler handler) {
  messageHandler_ = handler;
}

bool MqttService::connect() {
  if (isConnected()) {
    return true;
  }

  if (!identity_.hasCloudCredentials()) {
    Serial.println("MQTT credentials missing; skipping broker connection");
    return false;
  }

  Serial.printf("Connecting MQTT: %s:%u\n", config_.mqttHost.c_str(), config_.mqttPort);

  const bool connected = mqttClient_.connect(
      identity_.mqttClientId.c_str(),
      identity_.mqttUsername.c_str(),
      identity_.mqttPassword.c_str());

  if (!connected) {
    Serial.printf("MQTT connection failed, rc=%d\n", mqttClient_.state());
    return false;
  }

  Serial.println("MQTT connected");
  subscribeRuntimeTopics();
  return true;
}

void MqttService::loop() {
  if (!isConnected()) {
    const uint32_t now = millis();
    if (now - lastReconnectAttemptMs_ > 10000) {
      lastReconnectAttemptMs_ = now;
      connect();
    }
    return;
  }

  mqttClient_.loop();
}

bool MqttService::isConnected() {
  return mqttClient_.connected();
}

void MqttService::publishConfigGet(const DeviceIdentity& identity) {
  JsonDocument doc;
  doc["device_uid"] = identity.deviceUid;
  doc["firmware_version"] = identity.firmwareVersion;

  String payload;
  serializeJson(doc, payload);
  publishJson(MqttTopics::configGet(identity), payload);
}

void MqttService::publishConfigAck(const DeviceIdentity& identity, bool success, const String& message) {
  JsonDocument doc;
  doc["device_uid"] = identity.deviceUid;
  doc["success"] = success;
  doc["message"] = message;
  doc["timestamp_ms"] = millis();

  String payload;
  serializeJson(doc, payload);
  publishJson(MqttTopics::configAck(identity), payload);
}

void MqttService::publishHeartbeat(const DeviceIdentity& identity, const RuntimeContext& context) {
  JsonDocument doc;
  doc["device_uid"] = identity.deviceUid;
  doc["firmware_version"] = identity.firmwareVersion;
  doc["uptime_ms"] = millis();
  doc["free_heap"] = ESP.getFreeHeap();
  doc["config_version"] = context.configVersion;

  String payload;
  serializeJson(doc, payload);
  publishJson(MqttTopics::heartbeat(identity), payload);
}

void MqttService::publishTelemetry(const DeviceIdentity& identity, const String& telemetryJson) {
  publishJson(MqttTopics::telemetryUp(identity), telemetryJson);
}

void MqttService::publishGpioState(const DeviceIdentity& identity, uint8_t pin, const String& stateJson) {
  publishJson(MqttTopics::gpioState(identity, pin), stateJson, true);
}

void MqttService::subscribeRuntimeTopics() {
  mqttClient_.subscribe(MqttTopics::configUpdate(identity_).c_str(), 1);
  mqttClient_.subscribe(MqttTopics::gpioCommandWildcard(identity_).c_str(), 1);
}

void MqttService::onMessage(char* topic, uint8_t* payload, unsigned int length) {
  String body;
  body.reserve(length);
  for (unsigned int i = 0; i < length; i++) {
    body += static_cast<char>(payload[i]);
  }

  if (messageHandler_) {
    messageHandler_(String(topic), body);
  }
}

bool MqttService::publishJson(const String& topic, const String& json, bool retained) {
  if (!isConnected()) {
    return false;
  }
  return mqttClient_.publish(topic.c_str(), json.c_str(), retained);
}

}  // namespace SmartVerse
