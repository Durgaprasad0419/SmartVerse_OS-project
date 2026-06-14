from app.services.runtime_config_schema import RUNTIME_CONFIG_JSON_SCHEMA


def test_runtime_config_schema_requires_core_fields() -> None:
    assert "config_version" in RUNTIME_CONFIG_JSON_SCHEMA["required"]
    assert "checksum" in RUNTIME_CONFIG_JSON_SCHEMA["required"]
    assert "gpio_configs" in RUNTIME_CONFIG_JSON_SCHEMA["required"]
