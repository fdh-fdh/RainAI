from uuid import uuid4

from .data import load_demo_city
from .explanation import generate_explanation
from .forecasting import forecast_demands, forecast_supply
from .optimizer import optimize_allocation
from .repository import get_verified_contribution_total
from .scenarios import get_scenario_config
from .schemas import ForecastSummary, SimulationRequest, SimulationResponse, WeatherSummary
from .weather_provider import get_weather_context
from .wpi import calculate_all_wpi, calculate_scarcity


async def run_simulation(request: SimulationRequest) -> SimulationResponse:
    city = load_demo_city()
    scenario = get_scenario_config(request.scenario)
    weather = await get_weather_context(
        request.latitude,
        request.longitude,
        request.horizon_days,
        scenario,
    )
    supply = forecast_supply(city, weather["scenario"], scenario)
    supply = min(
        city.water_system.maximum_capacity_liters,
        supply + get_verified_contribution_total(),
    )
    demands = forecast_demands(city, weather["scenario"], scenario)
    total_demand = round(sum(item.demand_liters for item in demands), 2)
    scarcity = calculate_scarcity(supply, total_demand)
    prioritized = calculate_all_wpi(demands, scarcity, scenario.climate_risk)
    optimization = optimize_allocation(
        supply,
        city.water_system.emergency_reserve_liters,
        city.water_system.water_quality,
        prioritized,
    )
    weather_summary = WeatherSummary(
        source=weather["source"],
        using_fallback=weather["using_fallback"],
        updated_at=weather["updated_at"],
        **weather["scenario"],
    )
    forecast = ForecastSummary(
        available_water_liters=supply,
        allocatable_water_liters=optimization.allocatable_water_liters,
        total_demand_liters=total_demand,
        confidence=0.78 if not weather["using_fallback"] else 0.65,
    )
    explanation = generate_explanation(scenario, weather, forecast.model_dump(), optimization)
    warnings = []
    if weather["using_fallback"]:
        warnings.append("Live weather unavailable; using deterministic demo weather.")
    if optimization.status != "optimal":
        warnings.append("Human review is required.")
    return SimulationResponse(
        simulation_id=f"sim-{uuid4().hex[:8]}",
        status=optimization.status,
        scenario=request.scenario,
        weather=weather_summary,
        forecast=forecast,
        destinations=optimization.destinations,
        emergency_reserve_liters=city.water_system.emergency_reserve_liters,
        warnings=warnings,
        explanation=explanation,
        minimum_shortfall_liters=optimization.minimum_shortfall_liters,
        unmet_constraints=optimization.unmet_constraints or [],
    )
