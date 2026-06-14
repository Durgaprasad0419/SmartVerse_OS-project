"""dashboard builder

Revision ID: 0003_dashboard_builder
Revises: 0002_cloud_configuration
Create Date: 2026-06-13 00:00:00.000000
"""

from datetime import UTC, datetime
from typing import Sequence, Union
from uuid import UUID

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0003_dashboard_builder"
down_revision: Union[str, None] = "0002_cloud_configuration"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    dashboard_type = sa.Enum("HOME", "AGRICULTURE", "INDUSTRIAL", "HEALTHCARE", "CUSTOM", name="dashboard_type")
    dashboard_source = sa.Enum("AUTO_GENERATED", "TEMPLATE", "USER_CREATED", name="dashboard_source")
    dashboard_status = sa.Enum("ACTIVE", "ARCHIVED", name="dashboard_status")
    dashboard_type.create(op.get_bind(), checkfirst=True)
    dashboard_source.create(op.get_bind(), checkfirst=True)
    dashboard_status.create(op.get_bind(), checkfirst=True)

    op.add_column("component_types", sa.Column("compatible_widgets_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column("component_types", sa.Column("dashboard_category", sa.String(length=80), nullable=True))
    op.add_column("component_types", sa.Column("visualization_rules_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True))

    _backfill_component_widget_metadata()

    op.alter_column("component_types", "compatible_widgets_json", nullable=False)
    op.alter_column("component_types", "dashboard_category", nullable=False)
    op.alter_column("component_types", "visualization_rules_json", nullable=False)

    op.create_table(
        "dashboards",
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("device_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("dashboard_type", dashboard_type, nullable=False),
        sa.Column("source", dashboard_source, nullable=False),
        sa.Column("status", dashboard_status, nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False),
        sa.Column("layout_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"], name=op.f("fk_dashboards_device_id_devices"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], name=op.f("fk_dashboards_organization_id_organizations"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], name=op.f("fk_dashboards_project_id_projects"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dashboards")),
    )
    op.create_index(op.f("ix_dashboards_device_id"), "dashboards", ["device_id"], unique=False)
    op.create_index(op.f("ix_dashboards_organization_id"), "dashboards", ["organization_id"], unique=False)
    op.create_index(op.f("ix_dashboards_project_id"), "dashboards", ["project_id"], unique=False)

    op.create_table(
        "dashboard_pages",
        sa.Column("dashboard_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("layout_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["dashboard_id"], ["dashboards.id"], name=op.f("fk_dashboard_pages_dashboard_id_dashboards"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dashboard_pages")),
    )
    op.create_index(op.f("ix_dashboard_pages_dashboard_id"), "dashboard_pages", ["dashboard_id"], unique=False)

    op.create_table(
        "dashboard_widgets",
        sa.Column("page_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("device_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("gpio_configuration_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("widget_type", sa.String(length=80), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("x", sa.Integer(), nullable=False),
        sa.Column("y", sa.Integer(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("data_source_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("visualization_rules_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"], name=op.f("fk_dashboard_widgets_device_id_devices"), ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["gpio_configuration_id"], ["gpio_configurations.id"], name=op.f("fk_dashboard_widgets_gpio_configuration_id_gpio_configurations"), ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["page_id"], ["dashboard_pages.id"], name=op.f("fk_dashboard_widgets_page_id_dashboard_pages"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dashboard_widgets")),
    )
    op.create_index(op.f("ix_dashboard_widgets_device_id"), "dashboard_widgets", ["device_id"], unique=False)
    op.create_index(op.f("ix_dashboard_widgets_gpio_configuration_id"), "dashboard_widgets", ["gpio_configuration_id"], unique=False)
    op.create_index(op.f("ix_dashboard_widgets_page_id"), "dashboard_widgets", ["page_id"], unique=False)

    op.create_table(
        "widget_settings",
        sa.Column("widget_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("key", sa.String(length=120), nullable=False),
        sa.Column("value_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["widget_id"], ["dashboard_widgets.id"], name=op.f("fk_widget_settings_widget_id_dashboard_widgets"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_widget_settings")),
    )
    op.create_index(op.f("ix_widget_settings_widget_id"), "widget_settings", ["widget_id"], unique=False)

    op.create_table(
        "dashboard_templates",
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("dashboard_type", dashboard_type, nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("template_schema_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dashboard_templates")),
    )

    _seed_dashboard_templates()


def downgrade() -> None:
    op.drop_table("dashboard_templates")
    op.drop_index(op.f("ix_widget_settings_widget_id"), table_name="widget_settings")
    op.drop_table("widget_settings")
    op.drop_index(op.f("ix_dashboard_widgets_page_id"), table_name="dashboard_widgets")
    op.drop_index(op.f("ix_dashboard_widgets_gpio_configuration_id"), table_name="dashboard_widgets")
    op.drop_index(op.f("ix_dashboard_widgets_device_id"), table_name="dashboard_widgets")
    op.drop_table("dashboard_widgets")
    op.drop_index(op.f("ix_dashboard_pages_dashboard_id"), table_name="dashboard_pages")
    op.drop_table("dashboard_pages")
    op.drop_index(op.f("ix_dashboards_project_id"), table_name="dashboards")
    op.drop_index(op.f("ix_dashboards_organization_id"), table_name="dashboards")
    op.drop_index(op.f("ix_dashboards_device_id"), table_name="dashboards")
    op.drop_table("dashboards")

    op.drop_column("component_types", "visualization_rules_json")
    op.drop_column("component_types", "dashboard_category")
    op.drop_column("component_types", "compatible_widgets_json")

    bind = op.get_bind()
    sa.Enum(name="dashboard_status").drop(bind, checkfirst=True)
    sa.Enum(name="dashboard_source").drop(bind, checkfirst=True)
    sa.Enum(name="dashboard_type").drop(bind, checkfirst=True)


def _backfill_component_widget_metadata() -> None:
    metadata = {
        "relay": (["toggle_switch", "button", "status_badge"], "toggle_switch", "actuator", {"state_path": "state"}),
        "led": (["toggle_switch", "button", "rgb_color_picker", "status_badge"], "toggle_switch", "actuator", {"state_path": "brightness"}),
        "servo": (["servo_slider", "gauge", "numeric_card"], "servo_slider", "actuator", {"state_path": "angle", "min": 0, "max": 180}),
        "dht11": (["gauge", "line_chart", "numeric_card"], "gauge", "sensor", {"metrics": ["temperature_c", "humidity"]}),
        "dht22": (["gauge", "line_chart", "numeric_card"], "gauge", "sensor", {"metrics": ["temperature_c", "humidity"]}),
        "soil_moisture": (["gauge", "line_chart", "bar_chart", "numeric_card"], "gauge", "agriculture", {"metrics": ["moisture_percent", "raw"]}),
        "pir_motion": (["status_badge", "line_chart"], "status_badge", "sensor", {"state_path": "motion"}),
        "buzzer": (["button", "status_badge"], "button", "actuator", {"actions": ["beep", "on", "off"]}),
    }
    for key, (compatible, default_widget, category, rules) in metadata.items():
        op.execute(
            f"""
            UPDATE component_types
            SET compatible_widgets_json = '{_json_literal(compatible)}'::jsonb,
                dashboard_widget = '{default_widget}',
                dashboard_category = '{category}',
                visualization_rules_json = '{_json_literal(rules)}'::jsonb
            WHERE key = '{key}'
            """
        )
    op.execute(
        """
        UPDATE component_types
        SET compatible_widgets_json = COALESCE(compatible_widgets_json, '[]'::jsonb),
            dashboard_category = COALESCE(dashboard_category, 'general'),
            visualization_rules_json = COALESCE(visualization_rules_json, '{}'::jsonb)
        """
    )


def _seed_dashboard_templates() -> None:
    templates = sa.table(
        "dashboard_templates",
        sa.column("name", sa.String),
        sa.column("dashboard_type", sa.Enum(name="dashboard_type")),
        sa.column("description", sa.String),
        sa.column("template_schema_json", postgresql.JSONB),
        sa.column("enabled", sa.Boolean),
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    now = datetime.now(UTC)
    op.bulk_insert(
        templates,
        [
            {"name": "Home Dashboard", "dashboard_type": "HOME", "description": "Rooms, switches, locks, and device status.", "template_schema_json": {"pages": [{"name": "Home", "slug": "home"}]}, "enabled": True, "id": UUID("40000000-0000-0000-0000-000000000001"), "created_at": now, "updated_at": now},
            {"name": "Agriculture Dashboard", "dashboard_type": "AGRICULTURE", "description": "Soil, irrigation, pumps, and field sensors.", "template_schema_json": {"pages": [{"name": "Field", "slug": "field"}]}, "enabled": True, "id": UUID("40000000-0000-0000-0000-000000000002"), "created_at": now, "updated_at": now},
            {"name": "Industrial Dashboard", "dashboard_type": "INDUSTRIAL", "description": "Machine state, actuator controls, alarms, and telemetry.", "template_schema_json": {"pages": [{"name": "Operations", "slug": "operations"}]}, "enabled": True, "id": UUID("40000000-0000-0000-0000-000000000003"), "created_at": now, "updated_at": now},
            {"name": "Healthcare Dashboard", "dashboard_type": "HEALTHCARE", "description": "Device status, alert widgets, and monitored signals.", "template_schema_json": {"pages": [{"name": "Monitoring", "slug": "monitoring"}]}, "enabled": True, "id": UUID("40000000-0000-0000-0000-000000000004"), "created_at": now, "updated_at": now},
        ],
    )


def _json_literal(value: object) -> str:
    import json

    return json.dumps(value).replace("'", "''")
