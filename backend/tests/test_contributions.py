import pytest

from app.contributions import ContributionError, create_contribution, verify_contribution
from app.repository import reset_repository
from app.schemas import ContributionCreateRequest, ContributionVerifyRequest


def setup_function():
    reset_repository()


def test_verified_drought_contribution_issues_points_once():
    pending = create_contribution(
        ContributionCreateRequest(
            source_id="house-001",
            requested_liters=1000,
            water_quality="non_potable",
            scenario="drought",
        )
    )
    assert pending.status == "pending"
    assert pending.points_issued == 0
    rewarded = verify_contribution(
        pending.contribution_id,
        ContributionVerifyRequest(
            sensor_reading_liters=995,
            verified_water_quality="non_potable",
        ),
    )
    assert rewarded.status == "rewarded"
    assert rewarded.points_issued == 498

    with pytest.raises(ContributionError) as error:
        verify_contribution(
            pending.contribution_id,
            ContributionVerifyRequest(
                sensor_reading_liters=995,
                verified_water_quality="non_potable",
            ),
        )
    assert error.value.code == "contribution_already_processed"
