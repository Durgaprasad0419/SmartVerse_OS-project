"""cloud configuration platform

Revision ID: 0002_cloud_configuration
Revises: 0001_initial_schema
Create Date: 2026-06-13 00:00:00.000000
"""

from datetime import UTC, datetime
from typing import Sequence, Union
from uuid import UUID

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0002_cloud_configuration"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "component_categories",
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("icon", sa.String(length=80), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_component_categories")),
        sa.UniqueConstraint("slug", name="uq_component_categories_slug"),
    )
    op.create_index(op.f("ix_component_categories_slug"), "component_categories", ["slug"], unique=False)

    op.create_table(
        "component_protocols",
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_component_protocols")),
        sa.UniqueConstraint("slug", name="uq_component_protocols_slug"),
    )
    op.create_index(op.f("ix_component_protocols_slug"), "component_protocols", ["slug"], unique=False)

    op.create_table(
        "component_types",
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("protocol_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("key", sa.String(length=80), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("direction", sa.String(length=20), nullable=False),
        sa.Column("runtime_driver", sa.String(length=80), nullable=False),
        sa.Column("default_mode", sa.String(length=40), nullable=False),
        sa.Column("config_schema_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("default_config_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("capabilities_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("dashboard_widget", sa.String(length=80), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["component_categories.id"], name=op.f("fk_component_types_category_id_component_categories"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["protocol_id"], ["component_protocols.id"], name=op.f("fk_component_types_protocol_id_component_protocols"), ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_component_types")),
        sa.UniqueConstraint("key", name="uq_component_types_key"),
    )
    op.create_index(op.f("ix_component_types_category_id"), "component_types", ["category_id"], unique=False)
    op.create_index(op.f("ix_component_types_key"), "component_types", ["key"], unique=False)
    op.create_index(op.f("ix_component_types_protocol_id"), "component_types", ["protocol_id"], unique=False)

    op.create_table(
        "component_templates",
        sa.Column("component_type_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("config_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["component_type_id"], ["component_types.id"], name=op.f("fk_component_templates_component_type_id_component_types"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_component_templates")),
    )
    op.create_index(op.f("ix_component_templates_component_type_id"), "component_templates", ["component_type_id"], unique=False)

    op.create_table(
        "gpio_configurations",
        sa.Column("device_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("component_type_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("pin", sa.Integer(), nullable=False),
        sa.Column("mode", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("config_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["component_type_id"], ["component_types.id"], name=op.f("fk_gpio_configurations_component_type_id_component_types"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"], name=op.f("fk_gpio_configurations_device_id_devices"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_gpio_configurations")),
        sa.UniqueConstraint("device_id", "pin", name="uq_gpio_configurations_device_id_pin"),
    )
    op.create_index(op.f("ix_gpio_configurations_component_type_id"), "gpio_configurations", ["component_type_id"], unique=False)
    op.create_index(op.f("ix_gpio_configurations_device_id"), "gpio_configurations", ["device_id"], unique=False)

    op.create_table(
        "device_configurations",
        sa.Column("device_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("config_version", sa.Integer(), nullable=False),
        sa.Column("checksum", sa.String(length=64), nullable=False),
        sa.Column("runtime_config_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_ack_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_ack_status", sa.String(length=40), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"], name=op.f("fk_device_configurations_device_id_devices"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_device_configurations")),
        sa.UniqueConstraint("device_id", "config_version", name="uq_device_configurations_device_id_config_version"),
    )
    op.create_index(op.f("ix_device_configurations_device_id"), "device_configurations", ["device_id"], unique=False)

    op.create_table(
        "device_shadows",
        sa.Column("device_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("desired_state_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("reported_state_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("delta_state_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"], name=op.f("fk_device_shadows_device_id_devices"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_device_shadows")),
        sa.UniqueConstraint("device_id", name="uq_device_shadows_device_id"),
    )
    op.create_index(op.f("ix_device_shadows_device_id"), "device_shadows", ["device_id"], unique=False)

    _seed_catalog()


def downgrade() -> None:
    op.drop_index(op.f("ix_device_shadows_device_id"), table_name="device_shadows")
    op.drop_table("device_shadows")
    op.drop_index(op.f("ix_device_configurations_device_id"), table_name="device_configurations")
    op.drop_table("device_configurations")
    op.drop_index(op.f("ix_gpio_configurations_device_id"), table_name="gpio_configurations")
    op.drop_index(op.f("ix_gpio_configurations_component_type_id"), table_name="gpio_configurations")
    op.drop_table("gpio_configurations")
    op.drop_index(op.f("ix_component_templates_component_type_id"), table_name="component_templates")
    op.drop_table("component_templates")
    op.drop_index(op.f("ix_component_types_protocol_id"), table_name="component_types")
    op.drop_index(op.f("ix_component_types_key"), table_name="component_types")
    op.drop_index(op.f("ix_component_types_category_id"), table_name="component_types")
    op.drop_table("component_types")
    op.drop_index(op.f("ix_component_protocols_slug"), table_name="component_protocols")
    op.drop_table("component_protocols")
    op.drop_index(op.f("ix_component_categories_slug"), table_name="component_categories")
    op.drop_table("component_categories")


def _seed_catalog() -> None:
    categories = sa.table(
        "component_categories",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("name", sa.String),
        sa.column("slug", sa.String),
        sa.column("description", sa.String),
        sa.column("icon", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    protocols = sa.table(
        "component_protocols",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("name", sa.String),
        sa.column("slug", sa.String),
        sa.column("description", sa.String),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    types = sa.table(
        "component_types",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("category_id", postgresql.UUID(as_uuid=True)),
        sa.column("protocol_id", postgresql.UUID(as_uuid=True)),
        sa.column("key", sa.String),
        sa.column("display_name", sa.String),
        sa.column("description", sa.String),
        sa.column("direction", sa.String),
        sa.column("runtime_driver", sa.String),
        sa.column("default_mode", sa.String),
        sa.column("config_schema_json", postgresql.JSONB),
        sa.column("default_config_json", postgresql.JSONB),
        sa.column("capabilities_json", postgresql.JSONB),
        sa.column("dashboard_widget", sa.String),
        sa.column("enabled", sa.Boolean),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )

    now = datetime.now(UTC)
    sensor_id = UUID("10000000-0000-0000-0000-000000000001")
    actuator_id = UUID("10000000-0000-0000-0000-000000000002")
    digital_input_id = UUID("20000000-0000-0000-0000-000000000001")
    digital_output_id = UUID("20000000-0000-0000-0000-000000000002")
    analog_input_id = UUID("20000000-0000-0000-0000-000000000003")
    pwm_id = UUID("20000000-0000-0000-0000-000000000004")
    single_wire_id = UUID("20000000-0000-0000-0000-000000000005")

    op.bulk_insert(
        categories,
        [
            {"id": sensor_id, "name": "Sensor", "slug": "sensor", "description": "Input components that report measurements or events.", "icon": "activity", "created_at": now, "updated_at": now},
            {"id": actuator_id, "name": "Actuator", "slug": "actuator", "description": "Output components that can be controlled.", "icon": "toggle-left", "created_at": now, "updated_at": now},
        ],
    )
    op.bulk_insert(
        protocols,
        [
            {"id": digital_input_id, "name": "Digital Input", "slug": "digital_input", "description": "GPIO digital input.", "created_at": now, "updated_at": now},
            {"id": digital_output_id, "name": "Digital Output", "slug": "digital_output", "description": "GPIO digital output.", "created_at": now, "updated_at": now},
            {"id": analog_input_id, "name": "Analog Input", "slug": "analog_input", "description": "ADC input.", "created_at": now, "updated_at": now},
            {"id": pwm_id, "name": "PWM", "slug": "pwm", "description": "PWM output.", "created_at": now, "updated_at": now},
            {"id": single_wire_id, "name": "Single Wire", "slug": "single_wire", "description": "Single GPIO sensor protocol.", "created_at": now, "updated_at": now},
        ],
    )

    component_rows = [
        (UUID("30000000-0000-0000-0000-000000000001"), actuator_id, digital_output_id, "relay", "Relay", "Relay switch output.", "output", "relay", "output", "switch", {"actions": ["on", "off", "toggle"]}, {"active_high": True, "default_state": False}),
        (UUID("30000000-0000-0000-0000-000000000002"), actuator_id, pwm_id, "led", "LED", "Dimmable LED output.", "output", "led", "output", "switch", {"actions": ["on", "off"], "brightness": True}, {"active_high": True, "pwm": True, "brightness": 0}),
        (UUID("30000000-0000-0000-0000-000000000003"), actuator_id, pwm_id, "servo", "Servo", "Servo motor output.", "output", "servo", "output", "slider", {"actions": ["angle"], "min": 0, "max": 180}, {"default_angle": 90, "min_us": 500, "max_us": 2400}),
        (UUID("30000000-0000-0000-0000-000000000004"), sensor_id, single_wire_id, "dht11", "DHT11", "Temperature and humidity sensor.", "input", "dht11", "input", "gauge_chart", {"metrics": ["temperature_c", "humidity"]}, {"read_interval_ms": 5000}),
        (UUID("30000000-0000-0000-0000-000000000005"), sensor_id, single_wire_id, "dht22", "DHT22", "Temperature and humidity sensor.", "input", "dht22", "input", "gauge_chart", {"metrics": ["temperature_c", "humidity"]}, {"read_interval_ms": 5000}),
        (UUID("30000000-0000-0000-0000-000000000006"), sensor_id, analog_input_id, "soil_moisture", "Soil Moisture", "Analog soil moisture sensor.", "input", "soil_moisture", "input", "gauge_chart", {"metrics": ["moisture_percent", "raw"]}, {"dry_raw": 4095, "wet_raw": 1200, "read_interval_ms": 3000}),
        (UUID("30000000-0000-0000-0000-000000000007"), sensor_id, digital_input_id, "pir_motion", "PIR Sensor", "Motion detector.", "input", "pir_motion", "input", "presence", {"metrics": ["motion"]}, {"active_high": True}),
        (UUID("30000000-0000-0000-0000-000000000008"), actuator_id, pwm_id, "buzzer", "Buzzer", "Tone or beep output.", "output", "buzzer", "output", "button", {"actions": ["beep", "on", "off"]}, {"frequency": 2000, "pwm_channel": 1}),
    ]
    op.bulk_insert(
        types,
        [
            {
                "id": row[0],
                "category_id": row[1],
                "protocol_id": row[2],
                "key": row[3],
                "display_name": row[4],
                "description": row[5],
                "direction": row[6],
                "runtime_driver": row[7],
                "default_mode": row[8],
                "dashboard_widget": row[9],
                "capabilities_json": row[10],
                "default_config_json": row[11],
                "config_schema_json": {"type": "object"},
                "enabled": True,
                "created_at": now,
                "updated_at": now,
            }
            for row in component_rows
        ],
    )
