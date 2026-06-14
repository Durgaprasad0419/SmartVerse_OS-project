#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>
#include <memory>
#include <vector>

#include "DeviceIdentity.h"
#include "gpio/ComponentRegistry.h"
#include "mqtt/MqttService.h"

namespace SmartVerse {

class GpioRuntimeEngine {
 public:
  void begin(MqttService& mqtt, DeviceIdentity& identity);
  bool applyConfig(JsonArrayConst gpioConfigs);
  void loop();
  bool handleCommand(uint8_t pin, const String& commandJson);
  void publishAllStates();

 private:
  struct RuntimeDriver {
    uint8_t pin;
    String component;
    std::unique_ptr<ComponentDriver> driver;
  };

  ComponentRegistry registry_;
  std::vector<RuntimeDriver> drivers_;
  MqttService* mqtt_ = nullptr;
  DeviceIdentity* identity_ = nullptr;
  uint32_t lastStatePublishMs_ = 0;

  void clearDrivers();
  ComponentDriver* findDriver(uint8_t pin);
};

}  // namespace SmartVerse
