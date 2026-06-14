from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.device_config import GpioConfiguration


def generate_dashboard_schema(db: Session, device_id: UUID) -> dict:
    rows = list(
        db.scalars(
            select(GpioConfiguration)
            .options(joinedload(GpioConfiguration.component_type))
            .where(GpioConfiguration.device_id == device_id, GpioConfiguration.enabled.is_(True))
            .order_by(GpioConfiguration.pin)
        )
    )

    widgets = []
    for row in rows:
        component = row.component_type
        widgets.append(
            {
                "id": f"gpio-{row.pin}",
                "pin": row.pin,
                "title": row.name or component.display_name,
                "component": component.key,
                "driver": component.runtime_driver,
                "widget": _widget_for(component.dashboard_widget, component.key),
                "data_source": {
                    "type": "mqtt_state",
                    "path": f"gpio.{row.pin}",
                },
                "control": component.direction == "output",
                "capabilities": component.capabilities_json,
            }
        )

    return {
        "version": 1,
        "layout": "auto-grid",
        "widgets": widgets,
    }


def _widget_for(widget: str, component_key: str) -> str:
    if component_key in {"dht11", "dht22", "soil_moisture"}:
        return "gauge_chart"
    if component_key == "relay":
        return "switch"
    if component_key == "servo":
        return "slider"
    if component_key == "pir_motion":
        return "presence"
    if component_key == "buzzer":
        return "button"
    return widget
