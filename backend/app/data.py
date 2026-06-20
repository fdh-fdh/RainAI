import json
from functools import lru_cache
from pathlib import Path

from .schemas import DemoCity


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def load_demo_city() -> DemoCity:
    payload = json.loads((DATA_DIR / "demo_city.json").read_text(encoding="utf-8"))
    return DemoCity.model_validate(payload)


def load_demo_weather() -> dict:
    return json.loads((DATA_DIR / "demo_weather.json").read_text(encoding="utf-8"))
