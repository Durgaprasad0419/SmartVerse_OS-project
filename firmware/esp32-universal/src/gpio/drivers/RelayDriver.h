#pragma once

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class RelayDriver : public ComponentDriver {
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
  bool state_ = false;
  void writeState();
};

}  // namespace SmartVerse
