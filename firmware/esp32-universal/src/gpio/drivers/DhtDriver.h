#pragma once

#include <DHT.h>
#include <memory>

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

class DhtDriver : public ComponentDriver {
 public:
  explicit DhtDriver(uint8_t dhtType);

  const char* type() const override;
  ComponentKind kind() const override;
  bool configure(JsonObjectConst config) override;
  bool begin() override;
  void loop() override;
  bool handleCommand(JsonObjectConst command) override;
  String readStateJson() override;

 private:
  uint8_t dhtType_;
  std::unique_ptr<DHT> dht_;
  float temperatureC_ = NAN;
  float humidity_ = NAN;
  uint32_t readIntervalMs_ = 5000;
  uint32_t lastReadMs_ = 0;

  void readSensor();
};

}  // namespace SmartVerse
