from .schemas import ForecastedDestination, WPIComponents


def clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def calculate_scarcity(available_water: float, total_demand: float) -> float:
    if total_demand <= 0:
        return 0.0
    return clamp(max(0, total_demand - available_water) / total_demand)


def calculate_wpi(
    scarcity: float,
    infrastructure: float,
    vulnerability: float,
    climate_risk: float,
) -> tuple[float, WPIComponents]:
    components = WPIComponents(
        scarcity=clamp(scarcity),
        infrastructure=clamp(infrastructure),
        vulnerability=clamp(vulnerability),
        climate_risk=clamp(climate_risk),
    )
    score = (
        0.40 * components.scarcity
        + 0.25 * components.infrastructure
        + 0.20 * components.vulnerability
        + 0.15 * components.climate_risk
    )
    return round(score, 4), components


def calculate_all_wpi(
    destinations: list[ForecastedDestination],
    scarcity: float,
    climate_risk: float,
) -> list[ForecastedDestination]:
    output = []
    for destination in destinations:
        score, components = calculate_wpi(
            scarcity,
            destination.infrastructure_importance,
            destination.social_vulnerability,
            climate_risk,
        )
        output.append(destination.model_copy(update={"wpi": score, "wpi_components": components}))
    return output
