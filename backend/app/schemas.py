from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ScenarioName(str, Enum):
    normal = "normal"
    drought = "drought"
    storm = "storm"


class WaterQuality(str, Enum):
    non_potable = "non_potable"
    potable = "potable"


class SimulationRequest(BaseModel):
    scenario: ScenarioName
    latitude: float = Field(default=52.52, ge=-90, le=90)
    longitude: float = Field(default=13.41, ge=-180, le=180)
    horizon_days: int = Field(default=7, ge=1, le=14)


class WeatherSummary(BaseModel):
    source: str
    using_fallback: bool
    updated_at: str
    total_precipitation_mm: float
    total_evapotranspiration_mm: float
    maximum_temperature_c: float
    average_temperature_c: float


class ForecastSummary(BaseModel):
    available_water_liters: float
    allocatable_water_liters: float
    total_demand_liters: float
    confidence: float = Field(ge=0, le=1)


class WPIComponents(BaseModel):
    scarcity: float = Field(ge=0, le=1)
    infrastructure: float = Field(ge=0, le=1)
    vulnerability: float = Field(ge=0, le=1)
    climate_risk: float = Field(ge=0, le=1)


class DestinationResult(BaseModel):
    id: str
    name: str
    demand_liters: float
    safety_minimum_liters: float
    allocation_liters: float
    coverage: float = Field(ge=0, le=1)
    wpi: float = Field(ge=0, le=1)
    wpi_components: WPIComponents
    safety_minimum_satisfied: bool


class SimulationResponse(BaseModel):
    simulation_id: str
    status: Literal["optimal", "infeasible", "error"]
    scenario: ScenarioName
    weather: WeatherSummary
    forecast: ForecastSummary
    destinations: list[DestinationResult]
    emergency_reserve_liters: float
    warnings: list[str]
    explanation: str
    minimum_shortfall_liters: float | None = None
    unmet_constraints: list[str] = []


class DestinationConfig(BaseModel):
    id: str
    name: str
    baseline_demand_liters: float = Field(ge=0)
    safety_minimum_liters: float = Field(ge=0)
    infrastructure_importance: float = Field(ge=0, le=1)
    social_vulnerability: float = Field(ge=0, le=1)
    required_quality: WaterQuality


class WaterSystemConfig(BaseModel):
    current_storage_liters: float = Field(ge=0)
    maximum_capacity_liters: float = Field(gt=0)
    collection_area_m2: float = Field(gt=0)
    collection_efficiency: float = Field(ge=0, le=1)
    transfer_loss_rate: float = Field(ge=0, lt=1)
    emergency_reserve_liters: float = Field(ge=0)
    water_quality: WaterQuality


class DemoCity(BaseModel):
    name: str
    latitude: float
    longitude: float
    water_system: WaterSystemConfig
    destinations: list[DestinationConfig]


class ContributionCreateRequest(BaseModel):
    source_id: str = Field(min_length=1, max_length=80)
    requested_liters: float = Field(ge=10, le=3000)
    water_quality: WaterQuality = WaterQuality.non_potable
    scenario: ScenarioName


class ContributionVerifyRequest(BaseModel):
    sensor_reading_liters: float = Field(ge=0, le=3000)
    verified_water_quality: WaterQuality


class ContributionResponse(BaseModel):
    contribution_id: str
    source_id: str
    requested_liters: float
    verified_liters: float
    water_quality: WaterQuality
    scenario: ScenarioName
    status: Literal["pending", "rewarded"]
    points_issued: int
    scarcity_multiplier: float | None = None


class AgentRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    latitude: float = Field(default=52.52, ge=-90, le=90)
    longitude: float = Field(default=13.41, ge=-180, le=180)


class AgentResponse(BaseModel):
    intent: Literal["simulate_scenario", "compare_scenarios", "explain_allocation"]
    tool_calls: list[str]
    answer: str
    result: dict[str, Any] | list[dict[str, Any]]


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = {}


class ErrorResponse(BaseModel):
    error: ErrorDetail


class ForecastedDestination(BaseModel):
    id: str
    name: str
    demand_liters: float
    safety_minimum_liters: float
    infrastructure_importance: float
    social_vulnerability: float
    required_quality: WaterQuality
    wpi: float = 0
    wpi_components: WPIComponents | None = None
