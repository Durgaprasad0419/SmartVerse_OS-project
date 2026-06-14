#pragma once

#include <Arduino.h>

#include "DeviceIdentity.h"

namespace SmartVerse {

class LocalConfigStore {
 public:
  bool begin();
  DeviceIdentity loadIdentity();
  bool saveIdentity(const DeviceIdentity& identity);
  String loadRuntimeConfigJson();
  bool saveRuntimeConfigJson(const String& json);

 private:
  static constexpr const char* kIdentityPath = "/identity.json";
  static constexpr const char* kRuntimeConfigPath = "/runtime_config.json";

  String readFile(const char* path);
  bool writeFile(const char* path, const String& content);
};

}  // namespace SmartVerse
