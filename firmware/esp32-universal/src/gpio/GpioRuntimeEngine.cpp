#include "gpio/GpioRuntimeEngine.h"

namespace SmartVerse {

void GpioRuntimeEngine::begin(MqttService& mqtt, DeviceIdentity& identity) {
  mqtt_ = &mqtt;
  identity_ = &identity;
  registry_.registerDefaults();
}

bool GpioRuntimeEngine::applyConfig(JsonArrayConst gpioConfigs) {
  clearDrivers();

  for (JsonObjectConst item : gpioConfigs) {
    const uint8_t pin = item["pin"] | 255;
    const String component = item["component"] | "";

    if (pin == 255 || component.isEmpty()) {
      Serial.println("Skipping invalid GPIO config item");
      continue;
    }

    std::unique_ptr<ComponentDriver> driver = registry_.create(component);
    if (!driver) {
      Serial.printf("Unsupported component: %s\n", component.c_str());
      continue;
    }

    if (!driver->configure(item)) {
      Serial.printf("Driver configure failed: pin=%u component=%s\n", pin, component.c_str());
      continue;
    }

    if (!driver->begin()) {
      Serial.printf("Driver begin failed: pin=%u component=%s\n", pin, component.c_str());
      continue;
    }

    drivers_.push_back(RuntimeDriver{pin, component, std::move(driver)});
    Serial.printf("GPIO%u mapped to %s\n", pin, component.c_str());
  }

  publishAllStates();
  return true;
}

void GpioRuntimeEngine::loop() {
  for (auto& entry : drivers_) {
    entry.driver->loop();
  }

  const uint32_t now = millis();
  if (now - lastStatePublishMs_ > 10000) {
    lastStatePublishMs_ = now;
    publishAllStates();
  }
}

bool GpioRuntimeEngine::handleCommand(uint8_t pin, const String& commandJson) {
  ComponentDriver* driver = findDriver(pin);
  if (driver == nullptr) {
    return false;
  }

  JsonDocument doc;
  if (deserializeJson(doc, commandJson)) {
    return false;
  }

  const bool handled = driver->handleCommand(doc.as<JsonObjectConst>());
  if (handled && mqtt_ != nullptr && identity_ != nullptr && mqtt_->isConnected()) {
    mqtt_->publishGpioState(*identity_, pin, driver->readStateJson());
  }
  return handled;
}

void GpioRuntimeEngine::publishAllStates() {
  if (mqtt_ == nullptr || identity_ == nullptr || !mqtt_->isConnected()) {
    return;
  }

  for (auto& entry : drivers_) {
    mqtt_->publishGpioState(*identity_, entry.pin, entry.driver->readStateJson());
  }
}

void GpioRuntimeEngine::clearDrivers() {
  drivers_.clear();
}

ComponentDriver* GpioRuntimeEngine::findDriver(uint8_t pin) {
  for (auto& entry : drivers_) {
    if (entry.pin == pin) {
      return entry.driver.get();
    }
  }
  return nullptr;
}

}  // namespace SmartVerse
