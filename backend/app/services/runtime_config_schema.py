RUNTIME_CONFIG_JSON_SCHEMA: dict = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "SmartVerse ESP32 Runtime Configuration",
    "type": "object",
    "required": ["config_version", "checksum", "gpio_configs"],
    "properties": {
        "config_version": {"type": "integer", "minimum": 1},
        "checksum": {"type": "string", "minLength": 64, "maxLength": 64},
        "device_uid": {"type": "string"},
        "topic_prefix": {"type": "string"},
        "gpio_configs": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["pin", "component", "mode"],
                "properties": {
                    "pin": {"type": "integer", "minimum": 0, "maximum": 39},
                    "component": {"type": "string"},
                    "mode": {"type": "string"},
                    "name": {"type": "string"},
                    "enabled": {"type": "boolean"},
                },
                "additionalProperties": True,
            },
        },
        "created_at": {"type": "string", "format": "date-time"},
        "updated_at": {"type": "string", "format": "date-time"},
    },
    "additionalProperties": True,
}
