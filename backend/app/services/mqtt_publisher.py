import json
from dataclasses import dataclass

import paho.mqtt.client as mqtt

from app.core.config import settings


@dataclass(frozen=True)
class PublishResult:
    topic: str
    published: bool


class MqttPublisher:
    def publish_json(self, topic: str, payload: dict, retain: bool = False, qos: int = 1) -> PublishResult:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if settings.mqtt_username and settings.mqtt_password:
            client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
        if settings.mqtt_tls_enabled:
            client.tls_set()

        client.connect(settings.mqtt_broker_host, settings.mqtt_broker_port, keepalive=30)
        result = client.publish(topic, json.dumps(payload, separators=(",", ":"), sort_keys=True), qos=qos, retain=retain)
        result.wait_for_publish(timeout=5)
        client.disconnect()
        return PublishResult(topic=topic, published=result.is_published())
