from app.data import load_demo_city
from app.forecasting import forecast_demands, forecast_supply
from app.scenarios import get_scenario_config
from app.schemas import ScenarioName


WEATHER = {
    "total_precipitation_mm": 10,
    "total_evapotranspiration_mm": 12,
    "maximum_temperature_c": 28,
    "average_temperature_c": 22,
}


def test_rainfall_conversion_uses_one_liter_per_mm_square_meter():
    city = load_demo_city().model_copy(deep=True)
    city.water_system.current_storage_liters = 0
    city.water_system.collection_area_m2 = 1
    city.water_system.collection_efficiency = 1
    city.water_system.transfer_loss_rate = 0
    result = forecast_supply(city, {**WEATHER, "total_precipitation_mm": 1}, get_scenario_config(ScenarioName.normal))
    assert result == 1


def test_drought_supply_is_lower_and_demand_is_higher_than_normal():
    city = load_demo_city()
    normal = get_scenario_config(ScenarioName.normal)
    drought = get_scenario_config(ScenarioName.drought)
    normal_supply = forecast_supply(city, WEATHER, normal)
    drought_supply = forecast_supply(city, {**WEATHER, "total_precipitation_mm": 2}, drought)
    normal_demand = sum(item.demand_liters for item in forecast_demands(city, WEATHER, normal))
    drought_weather = {**WEATHER, "maximum_temperature_c": 36}
    drought_demand = sum(item.demand_liters for item in forecast_demands(city, drought_weather, drought))
    assert drought_supply < normal_supply
    assert drought_demand > normal_demand
