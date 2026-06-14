from uuid import UUID

from pydantic import BaseModel

from app.models.organization import OrganizationPlan, OrganizationStatus


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    plan: OrganizationPlan
    status: OrganizationStatus

    model_config = {"from_attributes": True}
