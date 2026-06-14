#pragma once

#include <Arduino.h>

#include "AppConfig.h"
#include "DeviceIdentity.h"

namespace SmartVerse {

class OtaService {
 public:
  void begin(const DeviceIdentity& identity, const AppConfig& config);
  void loop();
  void checkForUpdate();
  bool validateSignature(const String& firmwarePath, const String& signature);
  void markBootSuccessful();
  void rollback();

 private:
  DeviceIdentity identity_;
  AppConfig config_;
  uint32_t lastVersionCheckMs_ = 0;
};

}  // namespace SmartVerse
