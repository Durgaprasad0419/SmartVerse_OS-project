#include "gpio/drivers/ServoDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

const char* ServoDriver::type() const {
  return "servo";
}

ComponentKind ServoDriver::kind() const {
  return ComponentKind::Actuator;
}

bool ServoDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  angle_ = constrain(config["default_angle"] | 90, 0, 180);
  minUs_ = config["min_us"] | 500;
  maxUs_ = config["max_us"] | 2400;
  return pin_ > 0;
}

bool ServoDriver::begin() {
  servo_.attach(pin_, minUs_, maxUs_);
  servo_.write(angle_);
  return true;
}

void ServoDriver::loop() {
}

bool ServoDriver::handleCommand(JsonObjectConst command) {
  if (!command["angle"].is<int>()) {
    return false;
  }
  angle_ = constrain(command["angle"].as<int>(), 0, 180);
  servo_.write(angle_);
  return true;
}

String ServoDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  doc["angle"] = angle_;

  String json;
  serializeJson(doc, json);
  return json;
}

}  // namespace SmartVerse
