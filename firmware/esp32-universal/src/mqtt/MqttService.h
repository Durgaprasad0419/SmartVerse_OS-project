#pragma once

#include <Arduino.h>
#include <PubSubClient.h>
#include <WiFiClient.h>
#include <WiFiClientSecure.h>
#include <functional>

#include "AppConfig.h"
#include "DeviceIdentity.h"
#include "RuntimeTypes.h"

namespace SmartVerse {

using MqttMessageHandler = std::function<void(const String& topic, const String& payload)>;

class MqttService {
 public:
  void begin(const AppConfig& config, const DeviceIdentity& identity);
  void setMessageHandler(MqttMessageHandler handler);
  bool connect();
  void loop();
  bool isConnected();

  void publishConfigGet(const DeviceIdentity& identity);
  void publishConfigAck(const DeviceIdentity& identity, bool success, const String& message);
  void publishHeartbeat(const DeviceIdentity& identity, const RuntimeContext& context);
  void publishTelemetry(const DeviceIdentity& identity, const String& telemetryJson);
  void publishGpioState(const DeviceIdentity& identity, uint8_t pin, const String& stateJson);

 private:
  AppConfig config_;
  DeviceIdentity identity_;
  WiFiClient plainClient_;
  WiFiClientSecure secureClient_;
  PubSubClient mqttClient_;
  MqttMessageHandler messageHandler_;
  uint32_t lastReconnectAttemptMs_ = 0;

  void subscribeRuntimeTopics();
  void onMessage(char* topic, uint8_t* payload, unsigned int length);
  bool publishJson(const String& topic, const String& json, bool retained = false);
};

}  // namespace SmartVerse
