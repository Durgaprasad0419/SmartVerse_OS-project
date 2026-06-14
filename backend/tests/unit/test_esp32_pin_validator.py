from app.services.esp32_pin_validator import Esp32PinValidator


def test_rejects_flash_reserved_pins() -> None:
    result = Esp32PinValidator.validate(pin=6, direction="output", protocol_slug="digital_output")

    assert not result.valid
    assert any("reserved" in error for error in result.errors)


def test_rejects_output_on_input_only_pin() -> None:
    result = Esp32PinValidator.validate(pin=34, direction="output", protocol_slug="digital_output")

    assert not result.valid
    assert any("input-only" in error for error in result.errors)


def test_warns_for_boot_sensitive_pin() -> None:
    result = Esp32PinValidator.validate(pin=0, direction="input", protocol_slug="digital_input")

    assert result.valid
    assert result.warnings
