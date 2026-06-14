from uuid import UUID

from app.core.config import settings


class MqttTopicBuilder:
    def __init__(self, prefix: str = settings.mqtt_topic_prefix) -> None:
        self.prefix = prefix.strip("/")

    def base(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.prefix}/{org_id}/{project_id}/{device_id}"

    def config_update(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/config/update"

    def config_ack(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/config/ack"

    def shadow_get(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/shadow/get"

    def shadow_update(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/shadow/update"

    def shadow_delta(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/shadow/delta"

    def telemetry_up(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/telemetry/up"

    def lifecycle_heartbeat(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/lifecycle/heartbeat"

    def gpio_command(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str, gpio_pin: int) -> str:
        return f"{self.base(org_id, project_id, device_id)}/gpio/{gpio_pin}/command"

    def ota_available(self, org_id: UUID | str, project_id: UUID | str, device_id: UUID | str) -> str:
        return f"{self.base(org_id, project_id, device_id)}/ota/available"
