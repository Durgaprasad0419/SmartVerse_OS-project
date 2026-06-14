from dataclasses import dataclass


@dataclass(frozen=True)
class PinValidationResult:
    valid: bool
    warnings: list[str]
    errors: list[str]


class Esp32PinValidator:
    RESERVED_FLASH_PINS = set(range(6, 12))
    INPUT_ONLY_PINS = {34, 35, 36, 37, 38, 39}
    ADC_PINS = {32, 33, 34, 35, 36, 39}
    BOOT_SENSITIVE_PINS = {0, 2, 12, 15}

    @classmethod
    def validate(cls, pin: int, direction: str, protocol_slug: str) -> PinValidationResult:
        errors: list[str] = []
        warnings: list[str] = []

        if pin < 0 or pin > 39:
            errors.append("ESP32 GPIO pin must be between 0 and 39")
        if pin in cls.RESERVED_FLASH_PINS:
            errors.append("GPIO6-GPIO11 are reserved for onboard flash on most ESP32 boards")
        if direction == "output" and pin in cls.INPUT_ONLY_PINS:
            errors.append(f"GPIO{pin} is input-only and cannot drive an actuator")
        if protocol_slug == "analog_input" and pin not in cls.ADC_PINS:
            errors.append(f"GPIO{pin} is not a recommended ADC input pin")
        if pin in cls.BOOT_SENSITIVE_PINS:
            warnings.append(f"GPIO{pin} is boot-sensitive; use only when the connected circuit will not affect boot strapping")
        if pin in cls.INPUT_ONLY_PINS and direction == "input":
            warnings.append(f"GPIO{pin} is input-only and has no internal pull-up/pull-down")

        return PinValidationResult(valid=not errors, warnings=warnings, errors=errors)
