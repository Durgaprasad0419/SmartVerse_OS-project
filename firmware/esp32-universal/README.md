# SmartVerse OS Universal ESP32 Firmware

Universal runtime firmware for ESP32 devices.

The firmware is designed around one rule:

```text
No device-specific behavior is hardcoded in firmware.
All behavior comes from cloud configuration JSON or the locally cached copy.
```

## Phase 2 Module 1 Scope

This module creates the firmware architecture and folder structure:

- PlatformIO ESP32 project
- OTA-ready partition table
- Secure MQTT service skeleton
- Device bootstrap/config service skeleton
- LittleFS config cache foundation
- OTA service skeleton
- Runtime application shell

Dynamic GPIO drivers are added in the next module.

## Boot Flow

```text
ESP32 boot
  -> initialize serial logging
  -> mount LittleFS
  -> load device identity
  -> connect Wi-Fi
  -> connect MQTT over TLS-capable client
  -> bootstrap/register device if needed
  -> request cloud config
  -> fallback to local cached config if cloud unavailable
  -> apply runtime configuration
  -> run telemetry, command, heartbeat, OTA loops
```

## Folder Structure

```text
firmware/esp32-universal/
├── include/
│   ├── AppConfig.h
│   ├── DeviceIdentity.h
│   ├── FirmwareVersion.h
│   └── RuntimeTypes.h
├── partitions/
│   └── partitions_ota.csv
├── src/
│   ├── main.cpp
│   ├── app/
│   ├── bootstrap/
│   ├── config/
│   ├── gpio/
│   ├── mqtt/
│   ├── ota/
│   ├── storage/
│   └── wifi/
├── test/
│   └── README.md
└── platformio.ini
```
