from dataclasses import dataclass

from scipy.optimize import linprog

from .schemas import DestinationResult, ForecastedDestination, WaterQuality


QUALITY_LEVEL = {WaterQuality.non_potable: 0, WaterQuality.potable: 1}


@dataclass
class OptimizationResult:
    status: str
    destinations: list[DestinationResult]
    allocated_water_liters: float
    allocatable_water_liters: float
    minimum_shortfall_liters: float | None = None
    unmet_constraints: list[str] | None = None
    solver_message: str | None = None


def quality_compatible(available: WaterQuality, required: WaterQuality) -> bool:
    return QUALITY_LEVEL[available] >= QUALITY_LEVEL[required]


def optimize_allocation(
    available_water_liters: float,
    emergency_reserve_liters: float,
    available_quality: WaterQuality,
    destinations: list[ForecastedDestination],
) -> OptimizationResult:
    allocatable = max(0, available_water_liters - emergency_reserve_liters)
    minimum_required = sum(
        item.safety_minimum_liters
        for item in destinations
        if quality_compatible(available_quality, item.required_quality)
    )
    if minimum_required > allocatable:
        return OptimizationResult(
            status="infeasible",
            destinations=[],
            allocated_water_liters=0,
            allocatable_water_liters=allocatable,
            minimum_shortfall_liters=round(minimum_required - allocatable, 2),
            unmet_constraints=["safety_minimums"],
        )

    # Hard safety minimums protect baseline fairness; the remaining water is
    # assigned to the highest policy priority until each demand cap is reached.
    objective = [-item.wpi for item in destinations]
    bounds = [
        (item.safety_minimum_liters, item.demand_liters)
        if quality_compatible(available_quality, item.required_quality)
        else (0, 0)
        for item in destinations
    ]
    result = linprog(
        c=objective,
        A_ub=[[1.0] * len(destinations)],
        b_ub=[allocatable],
        bounds=bounds,
        method="highs",
    )
    if not result.success:
        return OptimizationResult(
            status="error",
            destinations=[],
            allocated_water_liters=0,
            allocatable_water_liters=allocatable,
            solver_message=result.message,
            unmet_constraints=["solver_failure"],
        )

    allocations = []
    for item, value in zip(destinations, result.x):
        amount = round(max(0, float(value)), 2)
        coverage = min(1.0, amount / item.demand_liters) if item.demand_liters else 1.0
        allocations.append(
            DestinationResult(
                id=item.id,
                name=item.name,
                demand_liters=item.demand_liters,
                safety_minimum_liters=item.safety_minimum_liters,
                allocation_liters=amount,
                coverage=round(coverage, 4),
                wpi=item.wpi,
                wpi_components=item.wpi_components,
                safety_minimum_satisfied=amount + 0.01 >= item.safety_minimum_liters,
            )
        )
    allocated = round(sum(item.allocation_liters for item in allocations), 2)
    if allocated > allocatable + 0.01:
        return OptimizationResult(
            status="error",
            destinations=allocations,
            allocated_water_liters=allocated,
            allocatable_water_liters=allocatable,
            solver_message="Solution exceeds allocatable water.",
            unmet_constraints=["water_balance"],
        )
    return OptimizationResult(
        status="optimal",
        destinations=allocations,
        allocated_water_liters=allocated,
        allocatable_water_liters=allocatable,
        solver_message=result.message,
    )
