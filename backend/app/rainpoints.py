def calculate_rainpoints(
    verified_liters: float,
    scarcity_multiplier: float,
    reliability_bonus: float = 1.0,
) -> int:
    multiplier = max(1.0, min(5.0, scarcity_multiplier))
    bonus = max(1.0, min(1.25, reliability_bonus))
    return round((verified_liters / 10) * multiplier * bonus)
