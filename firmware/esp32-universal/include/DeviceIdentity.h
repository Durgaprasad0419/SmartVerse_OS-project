#pragma once

#include <Arduino.h>

namespace SmartVerse {

struct DeviceIdentity {
  String deviceUid;
  String serialNumber;
  String boardType;
  String hardwareRevision;
  String firmwareVersion;
  String mqttUsername;
  String mqttPassword;
  String mqttClientId;
  String topicPrefix;

  bool hasCloudCredentials() const;
};

}  // namespace SmartVerse
