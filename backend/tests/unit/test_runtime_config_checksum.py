from app.services.device_config_service import checksum_config


def test_checksum_ignores_existing_checksum_field() -> None:
    config = {
        "config_version": 2,
        "checksum": "old",
        "gpio_configs": [{"pin": 23, "component": "relay", "mode": "output"}],
    }

    first = checksum_config(config)
    config["checksum"] = "changed"
    second = checksum_config(config)

    assert first == second
    assert len(first) == 64
