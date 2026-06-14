#pragma once

#include <Arduino.h>

#include "DeviceIdentity.h"

namespace SmartVerse {

class MqttTopics {
 public:
  static String base(const DeviceIdentity& identity);
  static String configGet(const DeviceIdentity& identity);
  static String configUpdate(const DeviceIdentity& identity);
  static String configAck(const DeviceIdentity& identity);
  static String gpioState(const DeviceIdentity& identity, uint8_t pin);
  static String gpioCommand(const DeviceIdentity& identity, uint8_t pin);
  static String gpioCommandWildcard(const DeviceIdentity& identity);
  static String telemetryUp(const DeviceIdentity& identity);
  static String heartbeat(const DeviceIdentity& identity);
};

}  // namespace SmartVerse
