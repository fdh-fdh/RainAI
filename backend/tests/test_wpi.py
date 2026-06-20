from app.wpi import calculate_scarcity, calculate_wpi


def test_wpi_is_bounded_and_components_are_exposed():
    score, components = calculate_wpi(2, 1.4, -1, 0.8)
    assert 0 <= score <= 1
    assert components.scarcity == 1
    assert components.infrastructure == 1
    assert components.vulnerability == 0


def test_scarcity_is_forecast_deficit_ratio():
    assert calculate_scarcity(20_000, 25_000) == 0.2
    assert calculate_scarcity(30_000, 25_000) == 0
