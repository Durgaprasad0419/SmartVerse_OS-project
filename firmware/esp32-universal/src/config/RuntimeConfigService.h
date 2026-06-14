#pragma once

#include <Arduino.h>

#include "DeviceIdentity.h"
#include "gpio/GpioRuntimeEngine.h"
#include "mqtt/MqttService.h"
#include "storage/LocalConfigStore.h"

namespace SmartVerse {

class RuntimeConfigService {
 public:
  void begin(DeviceIdentity& identity, MqttService& mqtt, LocalConfigStore& store, GpioRuntimeEngine& gpio);
  void loop();
  void requestCloudConfig();
  bool applyConfigJson(const String& json, bool fromCloud);

 private:
  DeviceIdentity* identity_ = nullptr;
  MqttService* mqtt_ = nullptr;
  LocalConfigStore* store_ = nullptr;
  GpioRuntimeEngine* gpio_ = nullptr;

  bool validateConfigJson(const String& json);
};

}  // namespace SmartVerse
