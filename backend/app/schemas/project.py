from uuid import UUID

from pydantic import BaseModel, Field

from app.models.project import ProjectDomainType, ProjectStatus


class ProjectCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=500)
    domain_type: ProjectDomainType = ProjectDomainType.GENERAL


class ProjectResponse(BaseModel):
    id: UUID
    organization_id: UUID
    name: str
    description: str | None
    domain_type: ProjectDomainType
    status: ProjectStatus

    model_config = {"from_attributes": True}
