#pragma once

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class LedDriver : public ComponentDriver {
 public:
  const char* type() const override;
  ComponentKind kind() const override;
  bool configure(JsonObjectConst config) override;
  bool begin() override;
  void loop() override;
  bool handleCommand(JsonObjectConst command) override;
  String readStateJson() override;

 private:
  bool activeHigh_ = true;
  uint8_t brightness_ = 0;
  uint8_t pwmChannel_ = 0;
  bool pwmEnabled_ = false;
  void writeBrightness();
};

}  // namespace SmartVerse
