#include "gpio/drivers/BuzzerDriver.h"

#include <ArduinoJson.h>

namespace SmartVerse {

const char* BuzzerDriver::type() const {
  return "buzzer";
}

ComponentKind BuzzerDriver::kind() const {
  return ComponentKind::Actuator;
}

bool BuzzerDriver::configure(JsonObjectConst config) {
  pin_ = config["pin"] | 0;
  pwmChannel_ = config["pwm_channel"] | 1;
  frequency_ = config["frequency"] | 2000;
  return pin_ > 0;
}

bool BuzzerDriver::begin() {
  ledcSetup(pwmChannel_, frequency_, 8);
  ledcAttachPin(pin_, pwmChannel_);
  stop();
  return true;
}

void BuzzerDriver::loop() {
  if (active_ && stopAtMs_ > 0 && millis() >= stopAtMs_) {
    stop();
  }
}

bool BuzzerDriver::handleCommand(JsonObjectConst command) {
  const String action = command["action"] | "";
  if (action == "off") {
    stop();
    return true;
  }

  if (action != "beep" && action != "on") {
    return false;
  }

  frequency_ = command["frequency"] | frequency_;
  const uint32_t durationMs = command["duration_ms"] | 0;
  ledcWriteTone(pwmChannel_, frequency_);
  active_ = true;
  stopAtMs_ = durationMs > 0 ? millis() + durationMs : 0;
  return true;
}

String BuzzerDriver::readStateJson() {
  JsonDocument doc;
  doc["component"] = type();
  doc["pin"] = pin_;
  doc["active"] = active_;
  doc["frequency"] = frequency_;

  String json;
  serializeJson(doc, json);
  return json;
}

void BuzzerDriver::stop() {
  ledcWriteTone(pwmChannel_, 0);
  active_ = false;
  stopAtMs_ = 0;
}

}  // namespace SmartVerse
