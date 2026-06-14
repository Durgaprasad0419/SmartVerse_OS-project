from enum import StrEnum
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class ProjectDomainType(StrEnum):
    HOME_AUTOMATION = "home_automation"
    SMART_AGRICULTURE = "smart_agriculture"
    INDUSTRIAL_AUTOMATION = "industrial_automation"
    HEALTHCARE = "healthcare"
    RESEARCH = "research"
    EDUCATION = "education"
    GENERAL = "general"


class ProjectStatus(StrEnum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class Project(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("organization_id", "name", name="uq_projects_organization_id_name"),
    )

    organization_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    domain_type: Mapped[ProjectDomainType] = mapped_column(
        Enum(ProjectDomainType, name="project_domain_type"),
        default=ProjectDomainType.GENERAL,
        nullable=False,
    )
    status: Mapped[ProjectStatus] = mapped_column(
        Enum(ProjectStatus, name="project_status"),
        default=ProjectStatus.ACTIVE,
        nullable=False,
    )

    organization = relationship("Organization", back_populates="projects")
    devices = relationship("Device", back_populates="project", cascade="all, delete-orphan")
