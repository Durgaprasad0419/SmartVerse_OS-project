#include "DeviceIdentity.h"

namespace SmartVerse {

bool DeviceIdentity::hasCloudCredentials() const {
  return !mqttUsername.isEmpty() && !mqttPassword.isEmpty() && !mqttClientId.isEmpty();
}

}  // namespace SmartVerse
