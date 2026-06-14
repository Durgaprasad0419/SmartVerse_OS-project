#pragma once

#include <Arduino.h>

namespace SmartVerse {

enum class RuntimeStatus {
  Booting,
  FilesystemReady,
  WifiConnected,
  MqttConnected,
  ConfigLoaded,
  Running,
  Degraded
};

struct RuntimeContext {
  RuntimeStatus status = RuntimeStatus::Booting;
  uint32_t lastHeartbeatMs = 0;
  uint32_t lastTelemetryMs = 0;
  uint32_t configVersion = 0;
  bool cloudConfigAvailable = false;
};

}  // namespace SmartVerse
