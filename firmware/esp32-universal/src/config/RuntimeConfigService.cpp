#include "config/RuntimeConfigService.h"

#include <ArduinoJson.h>

namespace SmartVerse {

void RuntimeConfigService::begin(DeviceIdentity& identity, MqttService& mqtt, LocalConfigStore& store, GpioRuntimeEngine& gpio) {
  identity_ = &identity;
  mqtt_ = &mqtt;
  store_ = &store;
  gpio_ = &gpio;
}

void RuntimeConfigService::loop() {
}

void RuntimeConfigService::requestCloudConfig() {
  if (mqtt_ == nullptr || identity_ == nullptr || !mqtt_->isConnected()) {
    return;
  }

  mqtt_->publishConfigGet(*identity_);
}

bool RuntimeConfigService::applyConfigJson(const String& json, bool fromCloud) {
  if (!validateConfigJson(json)) {
    if (mqtt_ != nullptr && identity_ != nullptr && mqtt_->isConnected()) {
      mqtt_->publishConfigAck(*identity_, false, "invalid_config_schema");
    }
    return false;
  }

  JsonDocument doc;
  deserializeJson(doc, json);
  if (gpio_ != nullptr) {
    gpio_->applyConfig(doc["gpio_configs"].as<JsonArrayConst>());
  }

  if (fromCloud && store_ != nullptr) {
    store_->saveRuntimeConfigJson(json);
  }

  Serial.println("Runtime configuration accepted");

  if (mqtt_ != nullptr && identity_ != nullptr && mqtt_->isConnected()) {
    mqtt_->publishConfigAck(*identity_, true, "applied");
  }
  return true;
}

bool RuntimeConfigService::validateConfigJson(const String& json) {
  JsonDocument doc;
  DeserializationError error = deserializeJson(doc, json);
  if (error) {
    Serial.printf("Config JSON parse error: %s\n", error.c_str());
    return false;
  }

  if (!doc["gpio_configs"].is<JsonArray>()) {
    Serial.println("Config JSON missing gpio_configs array");
    return false;
  }

  JsonArray configs = doc["gpio_configs"].as<JsonArray>();
  for (JsonObject item : configs) {
    if (!item["pin"].is<int>() || !item["component"].is<const char*>() || !item["mode"].is<const char*>()) {
      Serial.println("GPIO config item missing pin/component/mode");
      return false;
    }
  }

  return true;
}

}  // namespace SmartVerse
