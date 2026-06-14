#pragma once

#include <Arduino.h>

#include "AppConfig.h"
#include "DeviceIdentity.h"
#include "storage/LocalConfigStore.h"

namespace SmartVerse {

class DeviceBootstrapService {
 public:
  bool bootstrapIfNeeded(DeviceIdentity& identity, const AppConfig& config, LocalConfigStore& store);

 private:
  bool requestBootstrap(DeviceIdentity& identity, const AppConfig& config);
};

}  // namespace SmartVerse
