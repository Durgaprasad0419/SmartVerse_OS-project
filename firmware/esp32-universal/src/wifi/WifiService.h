#pragma once

#include <Arduino.h>
#include <WiFi.h>

#include "AppConfig.h"

namespace SmartVerse {

class WifiService {
 public:
  void begin(const AppConfig& config);
  bool connect();
  void loop();
  bool isConnected() const;

 private:
  AppConfig config_;
  uint32_t lastReconnectAttemptMs_ = 0;
};

}  // namespace SmartVerse
