#include "gpio/ComponentRegistry.h"

#include "gpio/drivers/BuzzerDriver.h"
#include "gpio/drivers/DhtDriver.h"
#include "gpio/drivers/LedDriver.h"
#include "gpio/drivers/PirMotionDriver.h"
#include "gpio/drivers/RelayDriver.h"
#include "gpio/drivers/ServoDriver.h"
#include "gpio/drivers/SoilMoistureDriver.h"

namespace SmartVerse {

void ComponentRegistry::registerDefaults() {
  registerDriver("relay", []() { return std::make_unique<RelayDriver>(); });
  registerDriver("led", []() { return std::make_unique<LedDriver>(); });
  registerDriver("servo", []() { return std::make_unique<ServoDriver>(); });
  registerDriver("dht11", []() { return std::make_unique<DhtDriver>(DHT11); });
  registerDriver("dht22", []() { return std::make_unique<DhtDriver>(DHT22); });
  registerDriver("soil_moisture", []() { return std::make_unique<SoilMoistureDriver>(); });
  registerDriver("pir_motion", []() { return std::make_unique<PirMotionDriver>(); });
  registerDriver("buzzer", []() { return std::make_unique<BuzzerDriver>(); });
}

void ComponentRegistry::registerDriver(const String& type, ComponentFactory factory) {
  for (auto& registration : registrations_) {
    if (registration.type == type) {
      registration.factory = factory;
      return;
    }
  }
  registrations_.push_back(ComponentRegistration{type, factory});
}

std::unique_ptr<ComponentDriver> ComponentRegistry::create(const String& type) const {
  for (const auto& registration : registrations_) {
    if (registration.type == type) {
      return registration.factory();
    }
  }
  return nullptr;
}

bool ComponentRegistry::supports(const String& type) const {
  for (const auto& registration : registrations_) {
    if (registration.type == type) {
      return true;
    }
  }
  return false;
}

}  // namespace SmartVerse
