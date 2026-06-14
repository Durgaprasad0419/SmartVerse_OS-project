#pragma once

#include <Arduino.h>

#include "RuntimeTypes.h"
#include "bootstrap/DeviceBootstrapService.h"
#include "config/RuntimeConfigService.h"
#include "gpio/GpioRuntimeEngine.h"
#include "mqtt/MqttService.h"
#include "ota/OtaService.h"
#include "storage/LocalConfigStore.h"
#include "wifi/WifiService.h"

namespace SmartVerse {

class SmartVerseRuntime {
 public:
  void begin();
  void loop();

 private:
  RuntimeContext context_;
  AppConfig appConfig_;
  DeviceIdentity identity_;
  WifiService wifi_;
  LocalConfigStore localConfigStore_;
  DeviceBootstrapService bootstrap_;
  MqttService mqtt_;
  GpioRuntimeEngine gpio_;
  RuntimeConfigService configService_;
  OtaService ota_;

  void loadIdentity();
  void connectNetwork();
  void connectMqtt();
  void loadRuntimeConfig();
  void publishHeartbeatIfDue();
  void publishTelemetryIfDue();
  void routeMqttMessage(const String& topic, const String& payload);
  bool tryExtractCommandPin(const String& topic, uint8_t& pin) const;
};

}  // namespace SmartVerse
