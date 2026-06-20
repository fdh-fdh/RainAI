from app.optimizer import optimize_allocation, quality_compatible
from app.schemas import ForecastedDestination, ScenarioName, WaterQuality, WPIComponents


def destination(identifier: str, demand: float, minimum: float, wpi: float):
    return ForecastedDestination(
        id=identifier,
        name=identifier.title(),
        demand_liters=demand,
        safety_minimum_liters=minimum,
        infrastructure_importance=wpi,
        social_vulnerability=0.5,
        required_quality=WaterQuality.non_potable,
        wpi=wpi,
        wpi_components=WPIComponents(
            scarcity=0.5,
            infrastructure=wpi,
            vulnerability=0.5,
            climate_risk=0.8,
        ),
    )


def test_optimizer_preserves_reserve_and_demand_caps():
    result = optimize_allocation(
        available_water_liters=20_000,
        emergency_reserve_liters=2_000,
        available_quality=WaterQuality.non_potable,
        destinations=[
            destination("hospital", 10_000, 6_000, 0.9),
            destination("school", 8_000, 3_000, 0.7),
            destination("homes", 12_000, 3_000, 0.6),
        ],
    )
    assert result.status == "optimal"
    assert result.allocated_water_liters <= 18_000
    assert all(item.allocation_liters <= item.demand_liters for item in result.destinations)
    assert all(item.safety_minimum_satisfied for item in result.destinations)
    hospital = next(item for item in result.destinations if item.id == "hospital")
    assert hospital.allocation_liters >= 6_000


def test_optimizer_reports_infeasible_minimums():
    result = optimize_allocation(
        available_water_liters=5_000,
        emergency_reserve_liters=1_000,
        available_quality=WaterQuality.non_potable,
        destinations=[destination("hospital", 8_000, 6_000, 0.9)],
    )
    assert result.status == "infeasible"
    assert result.minimum_shortfall_liters == 2_000


def test_quality_direction_is_safe():
    assert quality_compatible(WaterQuality.potable, WaterQuality.non_potable)
    assert not quality_compatible(WaterQuality.non_potable, WaterQuality.potable)
