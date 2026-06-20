# RainAI Demo API v1

Base URL: `http://127.0.0.1:8000`

All water volumes use litres, rainfall uses millimetres, temperatures use Celsius, scores and coverage use `0..1`, and timestamps use ISO 8601 UTC.

## `GET /health`

```json
{"status":"ok"}
```

## `POST /api/simulate`

Request:

```json
{
  "scenario": "drought",
  "latitude": 52.52,
  "longitude": 13.41,
  "horizon_days": 7
}
```

`scenario` is one of `normal`, `drought`, or `storm`.

Successful response:

```json
{
  "simulation_id": "sim-123",
  "status": "optimal",
  "scenario": "drought",
  "weather": {
    "source": "open_meteo_live",
    "using_fallback": false,
    "updated_at": "2026-06-20T10:00:00Z",
    "total_precipitation_mm": 4.2,
    "maximum_temperature_c": 34.0
  },
  "forecast": {
    "available_water_liters": 20000,
    "allocatable_water_liters": 18000,
    "total_demand_liters": 25000,
    "confidence": 0.78
  },
  "destinations": [
    {
      "id": "hospital",
      "name": "Hospital",
      "demand_liters": 8000,
      "safety_minimum_liters": 6000,
      "allocation_liters": 8000,
      "coverage": 1.0,
      "wpi": 0.92,
      "wpi_components": {
        "scarcity": 0.85,
        "infrastructure": 1.0,
        "vulnerability": 0.6,
        "climate_risk": 0.8
      }
    }
  ],
  "emergency_reserve_liters": 2000,
  "warnings": [],
  "explanation": "The hospital receives full coverage because..."
}
```

Infeasible response uses HTTP `200` because it is a valid optimization outcome:

```json
{
  "simulation_id": "sim-124",
  "status": "infeasible",
  "scenario": "drought",
  "weather": {},
  "forecast": {},
  "destinations": [],
  "emergency_reserve_liters": 2000,
  "warnings": ["Human review is required."],
  "explanation": "Safety minimums cannot all be satisfied.",
  "minimum_shortfall_liters": 2500,
  "unmet_constraints": ["safety_minimums"]
}
```

## `POST /api/agent/query`

Request:

```json
{
  "message": "What happens during a drought?",
  "latitude": 52.52,
  "longitude": 13.41
}
```

Response:

```json
{
  "intent": "simulate_scenario",
  "tool_calls": ["run_simulation"],
  "answer": "Under the drought scenario...",
  "result": {}
}
```

Supported intents: `simulate_scenario`, `compare_scenarios`, `explain_allocation`.

## `POST /api/contributions`

Request:

```json
{
  "source_id": "house-001",
  "requested_liters": 1000,
  "water_quality": "non_potable",
  "scenario": "drought"
}
```

Response:

```json
{
  "contribution_id": "ctr-123",
  "source_id": "house-001",
  "requested_liters": 1000,
  "verified_liters": 0,
  "water_quality": "non_potable",
  "scenario": "drought",
  "status": "pending",
  "points_issued": 0
}
```

## `POST /api/contributions/{id}/verify`

Request:

```json
{
  "sensor_reading_liters": 995,
  "verified_water_quality": "non_potable"
}
```

Response:

```json
{
  "contribution_id": "ctr-123",
  "status": "rewarded",
  "requested_liters": 1000,
  "verified_liters": 995,
  "scarcity_multiplier": 5.0,
  "rainpoints": 498
}
```

## Errors

Validation and operational failures use a consistent envelope:

```json
{
  "error": {
    "code": "contribution_already_processed",
    "message": "Contribution ctr-123 has already been rewarded.",
    "details": {}
  }
}
```

Error codes include `validation_error`, `not_found`, `weather_provider_unavailable`, `contribution_already_processed`, and `internal_error`.
