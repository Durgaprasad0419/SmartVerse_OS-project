#include "gpio/drivers/DhtDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

DhtDriver::DhtDriver(uint8_t dhtType) : dhtType_(dhtType) {
}

const char* DhtDriver::type() const {
  return dhtType_ == DHT11 ? "dht11" : "dht22";
}

ComponentKind DhtDriver::kind() const {
  return ComponentKind::Sensor;
}

bool DhtDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  readIntervalMs_ = config["read_interval_ms"] | 5000;
  return pin_ > 0;
}

bool DhtDriver::begin() {
  dht_ = std::make_unique<DHT>(pin_, dhtType_);
  dht_->begin();
  readSensor();
  return true;
}

void DhtDriver::loop() {
  const uint32_t now = millis();
  if (now - lastReadMs_ >= readIntervalMs_) {
    lastReadMs_ = now;
    readSensor();
  }
}

bool DhtDriver::handleCommand(JsonObjectConst command) {
  (void)command;
  return false;
}

String DhtDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  if (isnan(temperatureC_)) {
    doc["temperature_c"] = nullptr;
  } else {
    doc["temperature_c"] = temperatureC_;
  }
  if (isnan(humidity_)) {
    doc["humidity"] = nullptr;
  } else {
    doc["humidity"] = humidity_;
  }

  String json;
  serializeJson(doc, json);
  return json;
}

void DhtDriver::readSensor() {
  if (!dht_) {
    return;
  }

  const float humidity = dht_->readHumidity();
  const float temperature = dht_->readTemperature();
  if (!isnan(humidity)) {
    humidity_ = humidity;
  }
  if (!isnan(temperature)) {
    temperatureC_ = temperature;
  }
}

}  // namespace SmartVerse
