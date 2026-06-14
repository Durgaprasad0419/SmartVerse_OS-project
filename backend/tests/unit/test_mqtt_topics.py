from app.services.mqtt_topics import MqttTopicBuilder


def test_config_and_shadow_topics() -> None:
    builder = MqttTopicBuilder(prefix="svos")

    assert builder.config_update("org", "project", "device") == "svos/org/project/device/config/update"
    assert builder.config_ack("org", "project", "device") == "svos/org/project/device/config/ack"
    assert builder.shadow_delta("org", "project", "device") == "svos/org/project/device/shadow/delta"
