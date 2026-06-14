#include "storage/LocalConfigStore.h"

#include <ArduinoJson.h>
#include <LittleFS.h>

namespace SmartVerse {

bool LocalConfigStore::begin() {
  return LittleFS.begin(true);
}

DeviceIdentity LocalConfigStore::loadIdentity() {
  DeviceIdentity identity;
  const String json = readFile(kIdentityPath);
  if (json.isEmpty()) {
    return identity;
  }

  JsonDocument doc;
  if (deserializeJson(doc, json)) {
    return identity;
  }

  identity.deviceUid = doc["device_uid"] | "";
  identity.serialNumber = doc["serial_number"] | "";
  identity.hardwareRevision = doc["hardware_revision"] | "";
  identity.mqttUsername = doc["mqtt_username"] | "";
  identity.mqttPassword = doc["mqtt_password"] | "";
  identity.mqttClientId = doc["mqtt_client_id"] | "";
  identity.topicPrefix = doc["topic_prefix"] | "";
  return identity;
}

bool LocalConfigStore::saveIdentity(const DeviceIdentity& identity) {
  JsonDocument doc;
  doc["device_uid"] = identity.deviceUid;
  doc["serial_number"] = identity.serialNumber;
  doc["hardware_revision"] = identity.hardwareRevision;
  doc["mqtt_username"] = identity.mqttUsername;
  doc["mqtt_password"] = identity.mqttPassword;
  doc["mqtt_client_id"] = identity.mqttClientId;
  doc["topic_prefix"] = identity.topicPrefix;

  String json;
  serializeJson(doc, json);
  return writeFile(kIdentityPath, json);
}

String LocalConfigStore::loadRuntimeConfigJson() {
  return readFile(kRuntimeConfigPath);
}

bool LocalConfigStore::saveRuntimeConfigJson(const String& json) {
  return writeFile(kRuntimeConfigPath, json);
}

String LocalConfigStore::readFile(const char* path) {
  File file = LittleFS.open(path, "r");
  if (!file) {
    return "";
  }
  const String content = file.readString();
  file.close();
  return content;
}

bool LocalConfigStore::writeFile(const char* path, const String& content) {
  File file = LittleFS.open(path, "w");
  if (!file) {
    return false;
  }
  const size_t written = file.print(content);
  file.close();
  return written == content.length();
}

}  // namespace SmartVerse
