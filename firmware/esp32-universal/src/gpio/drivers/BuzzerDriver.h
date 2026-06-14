#pragma once

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class BuzzerDriver : public ComponentDriver {
 public:
  const char* type() const override;
  ComponentKind kind() const override;
  bool configure(JsonObjectConst config) override;
  bool begin() override;
  void loop() override;
  bool handleCommand(JsonObjectConst command) override;
  String readStateJson() override;

 private:
  uint8_t pwmChannel_ = 1;
  bool active_ = false;
  uint32_t stopAtMs_ = 0;
  uint16_t frequency_ = 2000;
  void stop();
};

}  // namespace SmartVerse
