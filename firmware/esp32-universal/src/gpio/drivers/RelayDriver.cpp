#include "gpio/drivers/RelayDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

const char* RelayDriver::type() const {
  return "relay";
}

ComponentKind RelayDriver::kind() const {
  return ComponentKind::Actuator;
}

bool RelayDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  activeHigh_ = config["active_high"] | true;
  state_ = config["default_state"] | false;
  return pin_ > 0;
}

bool RelayDriver::begin() {
  pinMode(pin_, OUTPUT);
  writeState();
  return true;
}

void RelayDriver::loop() {
}

bool RelayDriver::handleCommand(JsonObjectConst command) {
  const String action = command["action"] | "";
  if (action == "on") {
    state_ = true;
  } else if (action == "off") {
    state_ = false;
  } else if (action == "toggle") {
    state_ = !state_;
  } else if (command["state"].is<bool>()) {
    state_ = command["state"].as<bool>();
  } else {
    return false;
  }

  writeState();
  return true;
}

String RelayDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  doc["state"] = state_;

  String json;
  serializeJson(doc, json);
  return json;
}

void RelayDriver::writeState() {
  digitalWrite(pin_, state_ == activeHigh_ ? HIGH : LOW);
}

}  // namespace SmartVerse
