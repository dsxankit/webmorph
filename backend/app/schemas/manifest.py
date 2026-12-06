from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.context import ContextState

TemplateType = Literal["default", "investigation", "emergency", "executive", "accessible"]
DensityType = Literal["compact", "comfortable", "accessible"]
NavType = Literal["categories", "workflow", "emergency", "outline", "wizard"]


class LayoutSpec(BaseModel):
    template: TemplateType
    density: DensityType
    columns: int = Field(ge=1, le=12)
    high_contrast: bool = False


class NavigationSpec(BaseModel):
    type: NavType
    active_step: str
    steps: list[str]


class WidgetSpec(BaseModel):
    id: str
    title: str
    category: str
    step: str
    priority: int = Field(ge=1)
    span: int = Field(ge=1, le=12)
    props: dict = Field(default_factory=dict)


class TransformationMetrics(BaseModel):
    default_widgets: int = 16
    visible_widgets: int
    hidden_irrelevant_widgets: int
    noise_reduction_pct: float
    navigation_steps: int
    primary_task_status: Literal["Buried", "Prioritized"]


class UIManifest(BaseModel):
    intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    source: Literal["deterministic", "llm", "default"] = "deterministic"
    explanation: str
    extracted_filters: dict = Field(default_factory=dict)
    context: ContextState
    layout: LayoutSpec
    navigation: NavigationSpec
    widgets: list[WidgetSpec]
    controls: list[str]
    metrics: TransformationMetrics
    adaptation_applied: list[str] = Field(default_factory=list)