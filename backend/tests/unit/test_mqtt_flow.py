from app.services.mqtt_publisher import PublishResult


class FakePublisher:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict, bool, int]] = []

    def publish_json(self, topic: str, payload: dict, retain: bool = False, qos: int = 1) -> PublishResult:
        self.calls.append((topic, payload, retain, qos))
        return PublishResult(topic=topic, published=True)


def test_fake_mqtt_publisher_contract() -> None:
    publisher = FakePublisher()

    result = publisher.publish_json("svos/org/project/device/config/update", {"config_version": 1}, retain=True, qos=1)

    assert result.published
    assert publisher.calls == [("svos/org/project/device/config/update", {"config_version": 1}, True, 1)]
