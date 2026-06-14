#pragma once

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class SoilMoistureDriver : public ComponentDriver {
 public:
  const char* type() const override;
  ComponentKind kind() const override;
  bool configure(JsonObjectConst config) override;
  bool begin() override;
  void loop() override;
  bool handleCommand(JsonObjectConst command) override;
  String readStateJson() override;

 private:
  int raw_ = 0;
  int dryRaw_ = 4095;
  int wetRaw_ = 1200;
  uint32_t readIntervalMs_ = 3000;
  uint32_t lastReadMs_ = 0;
  void readSensor();
  int moisturePercent() const;
};

}  // namespace SmartVerse
