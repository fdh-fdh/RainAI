from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .schemas import SimulationRequest, SimulationResponse
from .simulation import run_simulation


settings = get_settings()

app = FastAPI(
    title="RainAI Demo API",
    version="1.0.0",
    description="Decision-support backend for the RainAI Hackathon MVP.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/simulate", response_model=SimulationResponse)
async def simulate(request: SimulationRequest) -> SimulationResponse:
    return await run_simulation(request)
