#include "gpio/drivers/SoilMoistureDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

const char* SoilMoistureDriver::type() const {
  return "soil_moisture";
}

ComponentKind SoilMoistureDriver::kind() const {
  return ComponentKind::Sensor;
}

bool SoilMoistureDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  dryRaw_ = config["dry_raw"] | 4095;
  wetRaw_ = config["wet_raw"] | 1200;
  readIntervalMs_ = config["read_interval_ms"] | 3000;
  return pin_ > 0;
}

bool SoilMoistureDriver::begin() {
  pinMode(pin_, INPUT);
  readSensor();
  return true;
}

void SoilMoistureDriver::loop() {
  const uint32_t now = millis();
  if (now - lastReadMs_ >= readIntervalMs_) {
    lastReadMs_ = now;
    readSensor();
  }
}

bool SoilMoistureDriver::handleCommand(JsonObjectConst command) {
  (void)command;
  return false;
}

String SoilMoistureDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  doc["raw"] = raw_;
  doc["moisture_percent"] = moisturePercent();

  String json;
  serializeJson(doc, json);
  return json;
}

void SoilMoistureDriver::readSensor() {
  raw_ = analogRead(pin_);
}

int SoilMoistureDriver::moisturePercent() const {
  if (dryRaw_ == wetRaw_) {
    return 0;
  }
  const int value = map(raw_, dryRaw_, wetRaw_, 0, 100);
  return constrain(value, 0, 100);
}

}  // namespace SmartVerse
