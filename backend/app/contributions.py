from uuid import uuid4

from .rainpoints import calculate_rainpoints
from .repository import ContributionRecord, get_contribution, save_contribution
from .scenarios import get_scenario_config
from .schemas import (
    ContributionCreateRequest,
    ContributionResponse,
    ContributionVerifyRequest,
)


class ContributionError(Exception):
    def __init__(self, code: str, message: str, status_code: int):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def to_response(record: ContributionRecord) -> ContributionResponse:
    return ContributionResponse(
        contribution_id=record.contribution_id,
        source_id=record.source_id,
        requested_liters=record.requested_liters,
        verified_liters=record.verified_liters,
        water_quality=record.water_quality,
        scenario=record.scenario,
        status=record.status,
        points_issued=record.points_issued,
        scarcity_multiplier=record.scarcity_multiplier,
    )


def create_contribution(request: ContributionCreateRequest) -> ContributionResponse:
    record = ContributionRecord(
        contribution_id=f"ctr-{uuid4().hex[:8]}",
        source_id=request.source_id,
        requested_liters=request.requested_liters,
        verified_liters=0,
        water_quality=request.water_quality,
        scenario=request.scenario,
        status="pending",
        points_issued=0,
    )
    save_contribution(record)
    return to_response(record)


def verify_contribution(
    contribution_id: str,
    request: ContributionVerifyRequest,
) -> ContributionResponse:
    record = get_contribution(contribution_id)
    if record is None:
        raise ContributionError("not_found", f"Contribution {contribution_id} does not exist.", 404)
    if record.status != "pending":
        raise ContributionError(
            "contribution_already_processed",
            f"Contribution {contribution_id} has already been rewarded.",
            409,
        )
    if request.verified_water_quality != record.water_quality:
        raise ContributionError(
            "water_quality_mismatch",
            "Verified water quality does not match the contribution declaration.",
            422,
        )

    verified = round(min(record.requested_liters, request.sensor_reading_liters), 2)
    multiplier = get_scenario_config(record.scenario).rainpoints_multiplier
    record.verified_liters = verified
    record.scarcity_multiplier = multiplier
    record.points_issued = calculate_rainpoints(verified, multiplier)
    record.status = "rewarded"
    save_contribution(record)
    return to_response(record)
