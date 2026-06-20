from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    weather_timeout_seconds: float
    weather_cache_minutes: int
    allowed_origins: list[str]


def get_settings() -> Settings:
    origins = os.getenv(
        "RAINAI_ALLOWED_ORIGINS",
        "http://127.0.0.1:5173,http://localhost:5173",
    )
    return Settings(
        weather_timeout_seconds=float(
            os.getenv("RAINAI_WEATHER_TIMEOUT_SECONDS", "10")
        ),
        weather_cache_minutes=int(
            os.getenv("RAINAI_WEATHER_CACHE_MINUTES", "30")
        ),
        allowed_origins=[item.strip() for item in origins.split(",") if item.strip()],
    )
