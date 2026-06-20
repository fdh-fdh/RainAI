from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .agent import run_agent
from .contributions import ContributionError, create_contribution, verify_contribution
from .schemas import (
    ContributionCreateRequest,
    ContributionResponse,
    ContributionVerifyRequest,
    AgentRequest,
    AgentResponse,
    SimulationRequest,
    SimulationResponse,
)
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


@app.post("/api/contributions", response_model=ContributionResponse, status_code=201)
def contribute(request: ContributionCreateRequest) -> ContributionResponse:
    return create_contribution(request)


@app.post("/api/contributions/{contribution_id}/verify", response_model=ContributionResponse)
def verify(contribution_id: str, request: ContributionVerifyRequest) -> ContributionResponse:
    try:
        return verify_contribution(contribution_id, request)
    except ContributionError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail={"code": error.code, "message": error.message, "details": {}},
        ) from error


@app.post("/api/agent/query", response_model=AgentResponse)
async def query_agent(request: AgentRequest) -> AgentResponse:
    return await run_agent(request)
