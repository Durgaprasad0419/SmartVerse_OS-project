#include "gpio/drivers/LedDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

const char* LedDriver::type() const {
  return "led";
}

ComponentKind LedDriver::kind() const {
  return ComponentKind::Actuator;
}

bool LedDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  activeHigh_ = config["active_high"] | true;
  brightness_ = config["brightness"] | 0;
  pwmChannel_ = config["pwm_channel"] | 0;
  pwmEnabled_ = config["pwm"] | true;
  return pin_ > 0;
}

bool LedDriver::begin() {
  if (pwmEnabled_) {
    ledcSetup(pwmChannel_, 5000, 8);
    ledcAttachPin(pin_, pwmChannel_);
  } else {
    pinMode(pin_, OUTPUT);
  }
  writeBrightness();
  return true;
}

void LedDriver::loop() {
}

bool LedDriver::handleCommand(JsonObjectConst command) {
  if (command["brightness"].is<int>()) {
    brightness_ = constrain(command["brightness"].as<int>(), 0, 255);
  } else if (command["state"].is<bool>()) {
    brightness_ = command["state"].as<bool>() ? 255 : 0;
  } else {
    return false;
  }

  writeBrightness();
  return true;
}

String LedDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  doc["brightness"] = brightness_;
  doc["state"] = brightness_ > 0;

  String json;
  serializeJson(doc, json);
  return json;
}

void LedDriver::writeBrightness() {
  const uint8_t value = activeHigh_ ? brightness_ : 255 - brightness_;
  if (pwmEnabled_) {
    ledcWrite(pwmChannel_, value);
  } else {
    digitalWrite(pin_, value > 0 ? HIGH : LOW);
  }
}

}  // namespace SmartVerse
