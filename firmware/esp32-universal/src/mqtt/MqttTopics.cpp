#include "mqtt/MqttTopics.h"

namespace SmartVerse {

String MqttTopics::base(const DeviceIdentity& identity) {
  if (!identity.topicPrefix.isEmpty()) {
    return identity.topicPrefix;
  }
  return "svos/unclaimed/unclaimed/" + identity.deviceUid;
}

String MqttTopics::configGet(const DeviceIdentity& identity) {
  return base(identity) + "/config/get";
}

String MqttTopics::configUpdate(const DeviceIdentity& identity) {
  return base(identity) + "/config/update";
}

String MqttTopics::configAck(const DeviceIdentity& identity) {
  return base(identity) + "/config/ack";
}

String MqttTopics::gpioState(const DeviceIdentity& identity, uint8_t pin) {
  return base(identity) + "/gpio/" + String(pin) + "/state";
}

String MqttTopics::gpioCommand(const DeviceIdentity& identity, uint8_t pin) {
  return base(identity) + "/gpio/" + String(pin) + "/command";
}

String MqttTopics::gpioCommandWildcard(const DeviceIdentity& identity) {
  return base(identity) + "/gpio/+/command";
}

String MqttTopics::telemetryUp(const DeviceIdentity& identity) {
  return base(identity) + "/telemetry/up";
}

String MqttTopics::heartbeat(const DeviceIdentity& identity) {
  return base(identity) + "/lifecycle/heartbeat";
}

}  // namespace SmartVerse
