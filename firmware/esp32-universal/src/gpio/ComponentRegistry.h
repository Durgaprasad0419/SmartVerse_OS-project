#pragma once

#include <Arduino.h>
#include <functional>
#include <memory>
#include <vector>

#include "gpio/ComponentDriver.h"

namespace SmartVerse {

using ComponentFactory = std::function<std::unique_ptr<ComponentDriver>()>;

struct ComponentRegistration {
  String type;
  ComponentFactory factory;
};

class ComponentRegistry {
 public:
  void registerDefaults();
  void registerDriver(const String& type, ComponentFactory factory);
  std::unique_ptr<ComponentDriver> create(const String& type) const;
  bool supports(const String& type) const;

 private:
  std::vector<ComponentRegistration> registrations_;
};

}  // namespace SmartVerse
