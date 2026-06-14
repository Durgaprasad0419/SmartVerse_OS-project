#include "ota/OtaService.h"

#include <Update.h>
#include <esp_ota_ops.h>

namespace SmartVerse {

void OtaService::begin(const DeviceIdentity& identity, const AppConfig& config) {
  identity_ = identity;
  config_ = config;
  markBootSuccessful();
}

void OtaService::loop() {
  const uint32_t now = millis();
  if (now - lastVersionCheckMs_ > 3600000) {
    lastVersionCheckMs_ = now;
    checkForUpdate();
  }
}

void OtaService::checkForUpdate() {
  Serial.println("OTA version check skeleton invoked");
}

bool OtaService::validateSignature(const String& firmwarePath, const String& signature) {
  (void)firmwarePath;
  (void)signature;
  Serial.println("OTA signature validation hook not yet implemented");
  return false;
}

void OtaService::markBootSuccessful() {
  const esp_err_t result = esp_ota_mark_app_valid_cancel_rollback();
  if (result == ESP_OK) {
    Serial.println("OTA boot marked successful");
  }
}

void OtaService::rollback() {
  Serial.println("OTA rollback requested");
  esp_ota_mark_app_invalid_rollback_and_reboot();
}

}  // namespace SmartVerse
