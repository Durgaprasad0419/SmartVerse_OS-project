#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>

namespace SmartVerse {

enum class ComponentKind {
  Sensor,
  Actuator
};

class ComponentDriver {
 public:
  virtual ~ComponentDriver() = default;

  virtual const char* type() const = 0;
  virtual ComponentKind kind() const = 0;
  virtual bool configure(JsonObjectConst config) = 0;
  virtual bool begin() = 0;
  virtual void loop() = 0;
  virtual bool handleCommand(JsonObjectConst command) = 0;
  virtual String readStateJson() = 0;

  uint8_t pin() const {
    return pin_;
  }

 protected:
  uint8_t pin_ = 0;
};

}  // namespace SmartVerse
