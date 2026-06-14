#pragma once

#include <Arduino.h>

namespace SmartVerse {

struct AppConfig {
  String apiBaseUrl;
  String mqttHost;
  uint16_t mqttPort;
  bool mqttTlsEnabled;
  String wifiSsid;
  String wifiPassword;

  static AppConfig defaults();
};

}  // namespace SmartVerse
