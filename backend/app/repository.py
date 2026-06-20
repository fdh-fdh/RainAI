from dataclasses import dataclass
from threading import Lock

from .schemas import ScenarioName, WaterQuality


@dataclass
class ContributionRecord:
    contribution_id: str
    source_id: str
    requested_liters: float
    verified_liters: float
    water_quality: WaterQuality
    scenario: ScenarioName
    status: str
    points_issued: int
    scarcity_multiplier: float | None = None


_contributions: dict[str, ContributionRecord] = {}
_lock = Lock()


def save_contribution(record: ContributionRecord) -> None:
    with _lock:
        _contributions[record.contribution_id] = record


def get_contribution(contribution_id: str) -> ContributionRecord | None:
    with _lock:
        return _contributions.get(contribution_id)


def get_verified_contribution_total() -> float:
    with _lock:
        return round(
            sum(item.verified_liters for item in _contributions.values() if item.status == "rewarded"),
            2,
        )


def reset_repository() -> None:
    with _lock:
        _contributions.clear()
