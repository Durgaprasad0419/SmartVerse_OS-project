#include "gpio/drivers/PirMotionDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

const char* PirMotionDriver::type() const {
  return "pir_motion";
}

ComponentKind PirMotionDriver::kind() const {
  return ComponentKind::Sensor;
}

bool PirMotionDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  activeHigh_ = config["active_high"] | true;
  return pin_ > 0;
}

bool PirMotionDriver::begin() {
  pinMode(pin_, INPUT);
  loop();
  return true;
}

void PirMotionDriver::loop() {
  const int value = digitalRead(pin_);
  motion_ = activeHigh_ ? value == HIGH : value == LOW;
}

bool PirMotionDriver::handleCommand(JsonObjectConst command) {
  (void)command;
  return false;
}

String PirMotionDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  doc["motion"] = motion_;

  String json;
  serializeJson(doc, json);
  return json;
}

}  // namespace SmartVerse
