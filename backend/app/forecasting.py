from .schemas import DemoCity, ForecastedDestination


def forecast_supply(city: DemoCity, weather: dict, scenario) -> float:
    system = city.water_system
    collected = (
        weather["total_precipitation_mm"]
        * system.collection_area_m2
        * system.collection_efficiency
    )
    collected_after_losses = collected * (1 - system.transfer_loss_rate)
    available = (
        system.current_storage_liters * scenario.storage_multiplier
        + collected_after_losses
    )
    return round(min(system.maximum_capacity_liters, max(0, available)), 2)


def temperature_multiplier(maximum_temperature_c: float) -> float:
    if maximum_temperature_c < 25:
        return 1.0
    if maximum_temperature_c < 30:
        return 1.05
    if maximum_temperature_c < 35:
        return 1.12
    return 1.2


def forecast_demands(city: DemoCity, weather: dict, scenario) -> list[ForecastedDestination]:
    heat = temperature_multiplier(weather["maximum_temperature_c"])
    return [
        ForecastedDestination(
            id=item.id,
            name=item.name,
            demand_liters=round(item.baseline_demand_liters * scenario.demand_multiplier * heat, 2),
            safety_minimum_liters=item.safety_minimum_liters,
            infrastructure_importance=item.infrastructure_importance,
            social_vulnerability=item.social_vulnerability,
            required_quality=item.required_quality,
        )
        for item in city.destinations
    ]
