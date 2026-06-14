"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-13 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    organization_plan = sa.Enum("FREE", "STARTUP", "BUSINESS", "ENTERPRISE", name="organization_plan")
    organization_status = sa.Enum("ACTIVE", "SUSPENDED", "DELETED", name="organization_status")
    user_role = sa.Enum("OWNER", "ADMIN", "ENGINEER", "OPERATOR", "VIEWER", name="user_role")
    user_status = sa.Enum("INVITED", "ACTIVE", "SUSPENDED", "DELETED", name="user_status")
    project_domain_type = sa.Enum(
        "HOME_AUTOMATION",
        "SMART_AGRICULTURE",
        "INDUSTRIAL_AUTOMATION",
        "HEALTHCARE",
        "RESEARCH",
        "EDUCATION",
        "GENERAL",
        name="project_domain_type",
    )
    project_status = sa.Enum("ACTIVE", "ARCHIVED", "DELETED", name="project_status")
    device_status = sa.Enum(
        "UNREGISTERED",
        "FACTORY_READY",
        "CLAIM_PENDING",
        "CLAIMED",
        "ACTIVE",
        "SUSPENDED",
        "DECOMMISSIONED",
        name="device_status",
    )
    device_connectivity_status = sa.Enum("UNKNOWN", "ONLINE", "OFFLINE", name="device_connectivity_status")
    device_credential_type = sa.Enum(
        "CLAIM_TOKEN",
        "MQTT_PASSWORD",
        "X509_CERTIFICATE",
        name="device_credential_type",
    )
    device_credential_status = sa.Enum("ACTIVE", "REVOKED", "EXPIRED", name="device_credential_status")

    organization_plan.create(op.get_bind(), checkfirst=True)
    organization_status.create(op.get_bind(), checkfirst=True)
    user_role.create(op.get_bind(), checkfirst=True)
    user_status.create(op.get_bind(), checkfirst=True)
    project_domain_type.create(op.get_bind(), checkfirst=True)
    project_status.create(op.get_bind(), checkfirst=True)
    device_status.create(op.get_bind(), checkfirst=True)
    device_connectivity_status.create(op.get_bind(), checkfirst=True)
    device_credential_type.create(op.get_bind(), checkfirst=True)
    device_credential_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "organizations",
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("plan", organization_plan, nullable=False),
        sa.Column("status", organization_status, nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_organizations")),
        sa.UniqueConstraint("slug", name=op.f("uq_organizations_slug")),
    )
    op.create_index(op.f("ix_organizations_slug"), "organizations", ["slug"], unique=False)

    op.create_table(
        "users",
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=160), nullable=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("status", user_status, nullable=False),
        sa.Column("is_email_verified", sa.Boolean(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], name=op.f("fk_users_organization_id_organizations"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("organization_id", "email", name="uq_users_organization_id_email"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)
    op.create_index(op.f("ix_users_organization_id"), "users", ["organization_id"], unique=False)

    op.create_table(
        "projects",
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("domain_type", project_domain_type, nullable=False),
        sa.Column("status", project_status, nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], name=op.f("fk_projects_organization_id_organizations"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_projects")),
        sa.UniqueConstraint("organization_id", "name", name="uq_projects_organization_id_name"),
    )
    op.create_index(op.f("ix_projects_organization_id"), "projects", ["organization_id"], unique=False)

    op.create_table(
        "devices",
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("device_uid", sa.String(length=80), nullable=False),
        sa.Column("serial_number", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=True),
        sa.Column("board_type", sa.String(length=80), nullable=False),
        sa.Column("firmware_version", sa.String(length=40), nullable=True),
        sa.Column("hardware_revision", sa.String(length=40), nullable=True),
        sa.Column("status", device_status, nullable=False),
        sa.Column("connectivity_status", device_connectivity_status, nullable=False),
        sa.Column("config_version", sa.Integer(), nullable=False),
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], name=op.f("fk_devices_organization_id_organizations"), ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], name=op.f("fk_devices_project_id_projects"), ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_devices")),
        sa.UniqueConstraint("device_uid", name="uq_devices_device_uid"),
        sa.UniqueConstraint("serial_number", name="uq_devices_serial_number"),
    )
    op.create_index(op.f("ix_devices_device_uid"), "devices", ["device_uid"], unique=False)
    op.create_index(op.f("ix_devices_organization_id"), "devices", ["organization_id"], unique=False)
    op.create_index(op.f("ix_devices_project_id"), "devices", ["project_id"], unique=False)
    op.create_index(op.f("ix_devices_serial_number"), "devices", ["serial_number"], unique=False)

    op.create_table(
        "device_credentials",
        sa.Column("device_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("credential_type", device_credential_type, nullable=False),
        sa.Column("credential_fingerprint", sa.String(length=128), nullable=False),
        sa.Column("secret_hash", sa.String(length=255), nullable=True),
        sa.Column("public_key", sa.String(length=2000), nullable=True),
        sa.Column("certificate_pem", sa.String(length=4000), nullable=True),
        sa.Column("status", device_credential_status, nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"], name=op.f("fk_device_credentials_device_id_devices"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_device_credentials")),
        sa.UniqueConstraint("device_id", "credential_type", "credential_fingerprint", name="uq_device_credentials_identity"),
    )
    op.create_index(op.f("ix_device_credentials_credential_fingerprint"), "device_credentials", ["credential_fingerprint"], unique=False)
    op.create_index(op.f("ix_device_credentials_device_id"), "device_credentials", ["device_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_device_credentials_device_id"), table_name="device_credentials")
    op.drop_index(op.f("ix_device_credentials_credential_fingerprint"), table_name="device_credentials")
    op.drop_table("device_credentials")

    op.drop_index(op.f("ix_devices_serial_number"), table_name="devices")
    op.drop_index(op.f("ix_devices_project_id"), table_name="devices")
    op.drop_index(op.f("ix_devices_organization_id"), table_name="devices")
    op.drop_index(op.f("ix_devices_device_uid"), table_name="devices")
    op.drop_table("devices")

    op.drop_index(op.f("ix_projects_organization_id"), table_name="projects")
    op.drop_table("projects")

    op.drop_index(op.f("ix_users_organization_id"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    op.drop_index(op.f("ix_organizations_slug"), table_name="organizations")
    op.drop_table("organizations")

    bind = op.get_bind()
    sa.Enum(name="device_credential_status").drop(bind, checkfirst=True)
    sa.Enum(name="device_credential_type").drop(bind, checkfirst=True)
    sa.Enum(name="device_connectivity_status").drop(bind, checkfirst=True)
    sa.Enum(name="device_status").drop(bind, checkfirst=True)
    sa.Enum(name="project_status").drop(bind, checkfirst=True)
    sa.Enum(name="project_domain_type").drop(bind, checkfirst=True)
    sa.Enum(name="user_status").drop(bind, checkfirst=True)
    sa.Enum(name="user_role").drop(bind, checkfirst=True)
    sa.Enum(name="organization_status").drop(bind, checkfirst=True)
    sa.Enum(name="organization_plan").drop(bind, checkfirst=True)
