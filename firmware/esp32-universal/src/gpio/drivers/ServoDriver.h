#pragma once

#include <ESP32Servo.h>

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class ServoDriver : public ComponentDriver {
 public:
  const char* type() const override;
  ComponentKind kind() const override;
  bool configure(JsonObjectConst config) override;
  bool begin() override;
  void loop() override;
  bool handleCommand(JsonObjectConst command) override;
  String readStateJson() override;

 private:
  Servo servo_;
  int angle_ = 90;
  int minUs_ = 500;
  int maxUs_ = 2400;
};

}  // namespace SmartVerse
