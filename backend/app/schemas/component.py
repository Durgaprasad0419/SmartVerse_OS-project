from uuid import UUID

from pydantic import BaseModel, Field


class ComponentCategoryResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    icon: str | None

    model_config = {"from_attributes": True}


class ComponentProtocolResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None

    model_config = {"from_attributes": True}


class ComponentTypeCreateRequest(BaseModel):
    category_id: UUID
    protocol_id: UUID
    key: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9_]+$")
    display_name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    direction: str = Field(pattern=r"^(input|output)$")
    runtime_driver: str = Field(min_length=2, max_length=80)
    default_mode: str = Field(min_length=2, max_length=40)
    config_schema_json: dict = Field(default_factory=dict)
    default_config_json: dict = Field(default_factory=dict)
    capabilities_json: dict = Field(default_factory=dict)
    dashboard_widget: str = Field(min_length=2, max_length=80)
    compatible_widgets_json: list[str] = Field(default_factory=list)
    dashboard_category: str = Field(default="general", max_length=80)
    visualization_rules_json: dict = Field(default_factory=dict)
    enabled: bool = True


class ComponentTypeResponse(BaseModel):
    id: UUID
    category_id: UUID
    protocol_id: UUID
    key: str
    display_name: str
    description: str | None
    direction: str
    runtime_driver: str
    default_mode: str
    config_schema_json: dict
    default_config_json: dict
    capabilities_json: dict
    dashboard_widget: str
    compatible_widgets_json: list
    dashboard_category: str
    visualization_rules_json: dict
    enabled: bool

    model_config = {"from_attributes": True}
