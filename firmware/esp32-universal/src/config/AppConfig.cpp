#include "AppConfig.h"

namespace SmartVerse {

#ifndef SMARTVERSE_API_BASE_URL
#define SMARTVERSE_API_BASE_URL "https://api.smartverseos.local/api/v1"
#endif

#ifndef SMARTVERSE_MQTT_HOST
#define SMARTVERSE_MQTT_HOST "broker.smartverseos.local"
#endif

#ifndef SMARTVERSE_MQTT_PORT
#define SMARTVERSE_MQTT_PORT 8883
#endif

#ifndef SMARTVERSE_MQTT_TLS_ENABLED
#define SMARTVERSE_MQTT_TLS_ENABLED 1
#endif

#ifndef SMARTVERSE_WIFI_SSID
#define SMARTVERSE_WIFI_SSID ""
#endif

#ifndef SMARTVERSE_WIFI_PASSWORD
#define SMARTVERSE_WIFI_PASSWORD ""
#endif

AppConfig AppConfig::defaults() {
  AppConfig config;
  config.apiBaseUrl = SMARTVERSE_API_BASE_URL;
  config.mqttHost = SMARTVERSE_MQTT_HOST;
  config.mqttPort = SMARTVERSE_MQTT_PORT;
  config.mqttTlsEnabled = SMARTVERSE_MQTT_TLS_ENABLED == 1;
  config.wifiSsid = SMARTVERSE_WIFI_SSID;
  config.wifiPassword = SMARTVERSE_WIFI_PASSWORD;
  return config;
}

}  // namespace SmartVerse
