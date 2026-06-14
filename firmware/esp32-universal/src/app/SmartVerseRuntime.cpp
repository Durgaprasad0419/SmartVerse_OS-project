#include "app/SmartVerseRuntime.h"

#include "FirmwareVersion.h"
#include "mqtt/MqttTopics.h"

namespace SmartVerse {

void SmartVerseRuntime::begin() {
  Serial.println();
  Serial.println("SmartVerse OS Universal ESP32 Runtime starting");
  Serial.printf("Firmware: %s %s (%s)\n", SMARTVERSE_FIRMWARE_NAME, SMARTVERSE_FIRMWARE_VERSION, SMARTVERSE_FIRMWARE_CHANNEL);

  appConfig_ = AppConfig::defaults();

  if (!localConfigStore_.begin()) {
    Serial.println("LittleFS mount failed; runtime will continue without local cache");
    context_.status = RuntimeStatus::Degraded;
  } else {
    context_.status = RuntimeStatus::FilesystemReady;
  }

  loadIdentity();
  connectNetwork();
  connectMqtt();
  loadRuntimeConfig();

  ota_.begin(identity_, appConfig_);
  context_.status = RuntimeStatus::Running;
}

void SmartVerseRuntime::loop() {
  wifi_.loop();
  mqtt_.loop();
  configService_.loop();
  gpio_.loop();
  ota_.loop();
  publishHeartbeatIfDue();
  publishTelemetryIfDue();
}

void SmartVerseRuntime::loadIdentity() {
  identity_ = localConfigStore_.loadIdentity();

  if (identity_.deviceUid.isEmpty()) {
    identity_.deviceUid = "SVOS-" + String((uint32_t)ESP.getEfuseMac(), HEX);
  }
  if (identity_.serialNumber.isEmpty()) {
    identity_.serialNumber = identity_.deviceUid;
  }
  identity_.boardType = SMARTVERSE_BOARD;
  identity_.firmwareVersion = SMARTVERSE_FIRMWARE_VERSION;

  Serial.printf("Device UID: %s\n", identity_.deviceUid.c_str());
}

void SmartVerseRuntime::connectNetwork() {
  wifi_.begin(appConfig_);
  if (wifi_.connect()) {
    context_.status = RuntimeStatus::WifiConnected;
    bootstrap_.bootstrapIfNeeded(identity_, appConfig_, localConfigStore_);
  } else {
    Serial.println("Wi-Fi unavailable; attempting offline runtime from cache");
    context_.status = RuntimeStatus::Degraded;
  }
}

void SmartVerseRuntime::connectMqtt() {
  mqtt_.begin(appConfig_, identity_);
  mqtt_.setMessageHandler([this](const String& topic, const String& payload) {
    routeMqttMessage(topic, payload);
  });
  if (wifi_.isConnected() && mqtt_.connect()) {
    context_.status = RuntimeStatus::MqttConnected;
  }
}

void SmartVerseRuntime::loadRuntimeConfig() {
  gpio_.begin(mqtt_, identity_);
  configService_.begin(identity_, mqtt_, localConfigStore_, gpio_);

  if (mqtt_.isConnected()) {
    configService_.requestCloudConfig();
  }

  const String cachedConfig = localConfigStore_.loadRuntimeConfigJson();
  if (!cachedConfig.isEmpty()) {
    configService_.applyConfigJson(cachedConfig, false);
    context_.cloudConfigAvailable = false;
    context_.status = RuntimeStatus::ConfigLoaded;
  }
}

void SmartVerseRuntime::publishHeartbeatIfDue() {
  const uint32_t now = millis();
  if (now - context_.lastHeartbeatMs < 30000) {
    return;
  }

  context_.lastHeartbeatMs = now;
  if (mqtt_.isConnected()) {
    mqtt_.publishHeartbeat(identity_, context_);
  }
}

void SmartVerseRuntime::publishTelemetryIfDue() {
  const uint32_t now = millis();
  if (now - context_.lastTelemetryMs < 30000) {
    return;
  }

  context_.lastTelemetryMs = now;
  gpio_.publishAllStates();
}

void SmartVerseRuntime::routeMqttMessage(const String& topic, const String& payload) {
  if (topic == MqttTopics::configUpdate(identity_)) {
    configService_.applyConfigJson(payload, true);
    return;
  }

  uint8_t commandPin = 0;
  if (tryExtractCommandPin(topic, commandPin)) {
    gpio_.handleCommand(commandPin, payload);
  }
}

bool SmartVerseRuntime::tryExtractCommandPin(const String& topic, uint8_t& pin) const {
  const String base = MqttTopics::base(identity_) + "/gpio/";
  if (!topic.startsWith(base) || !topic.endsWith("/command")) {
    return false;
  }

  const int start = base.length();
  const int end = topic.indexOf("/command", start);
  if (end <= start) {
    return false;
  }

  pin = static_cast<uint8_t>(topic.substring(start, end).toInt());
  return pin > 0;
}

}  // namespace SmartVerse
