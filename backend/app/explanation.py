def generate_explanation(scenario, weather: dict, forecast: dict, optimization) -> str:
    if optimization.status == "infeasible":
        return (
            f"The {scenario.name.value} scenario cannot satisfy all safety minimums. "
            f"The minimum shortfall is {optimization.minimum_shortfall_liters:,.0f} litres. "
            "Human review is required."
        )
    if optimization.status != "optimal":
        return "The optimizer could not produce a validated allocation. Human review is required."

    highest = max(optimization.destinations, key=lambda item: item.wpi)
    fallback_note = " Cached demo weather was used." if weather["using_fallback"] else ""
    return (
        f"Under the {scenario.name.value} scenario, "
        f"{forecast['available_water_liters']:,.0f} litres are available. "
        f"{highest.name} receives the strongest protection because it has the highest WPI "
        f"of {highest.wpi:.2f}. The emergency reserve remains protected.{fallback_note}"
    )
