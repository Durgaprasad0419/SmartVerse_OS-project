#pragma once

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class PirMotionDriver : public ComponentDriver {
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
  bool motion_ = false;
};

}  // namespace SmartVerse
