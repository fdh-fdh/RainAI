from dataclasses import dataclass

from .schemas import ScenarioName


@dataclass(frozen=True)
class ScenarioConfig:
    name: ScenarioName
    rainfall_multiplier: float
    demand_multiplier: float
    temperature_delta: float
    storage_multiplier: float
    climate_risk: float
    rainpoints_multiplier: float


SCENARIOS = {
    ScenarioName.normal: ScenarioConfig(
        name=ScenarioName.normal,
        rainfall_multiplier=1.0,
        demand_multiplier=1.0,
        temperature_delta=0,
        storage_multiplier=1.0,
        climate_risk=0.2,
        rainpoints_multiplier=1.0,
    ),
    ScenarioName.drought: ScenarioConfig(
        name=ScenarioName.drought,
        rainfall_multiplier=0.2,
        demand_multiplier=1.2,
        temperature_delta=6,
        storage_multiplier=0.55,
        climate_risk=0.9,
        rainpoints_multiplier=5.0,
    ),
    ScenarioName.storm: ScenarioConfig(
        name=ScenarioName.storm,
        rainfall_multiplier=2.2,
        demand_multiplier=0.9,
        temperature_delta=-2,
        storage_multiplier=0.9,
        climate_risk=0.6,
        rainpoints_multiplier=2.0,
    ),
}


def get_scenario_config(name: ScenarioName) -> ScenarioConfig:
    return SCENARIOS[name]
