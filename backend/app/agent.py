import asyncio

from .schemas import AgentRequest, AgentResponse, ScenarioName, SimulationRequest
from .simulation import run_simulation


def detect_scenario(message: str) -> ScenarioName:
    lowered = message.lower()
    if any(word in lowered for word in ("storm", "heavy rain", "flood")):
        return ScenarioName.storm
    if any(word in lowered for word in ("normal", "baseline", "usual")):
        return ScenarioName.normal
    return ScenarioName.drought


def detect_intent(message: str) -> str:
    lowered = message.lower()
    if any(word in lowered for word in ("compare", "difference", "versus", " vs ")):
        return "compare_scenarios"
    if any(word in lowered for word in ("why", "explain", "reason")):
        return "explain_allocation"
    return "simulate_scenario"


async def run_agent(request: AgentRequest) -> AgentResponse:
    intent = detect_intent(request.message)
    if intent == "compare_scenarios":
        results = await asyncio.gather(
            *[
                run_simulation(
                    SimulationRequest(
                        scenario=scenario,
                        latitude=request.latitude,
                        longitude=request.longitude,
                        horizon_days=7,
                    )
                )
                for scenario in ScenarioName
            ]
        )
        payloads = [item.model_dump(mode="json") for item in results]
        answer = (
            "RainAI compared normal, drought, and storm conditions. "
            "The drought case has the largest supply-demand pressure; inspect each allocation for details."
        )
        return AgentResponse(
            intent="compare_scenarios",
            tool_calls=["run_simulation:normal", "run_simulation:drought", "run_simulation:storm"],
            answer=answer,
            result=payloads,
        )

    scenario = detect_scenario(request.message)
    result = await run_simulation(
        SimulationRequest(
            scenario=scenario,
            latitude=request.latitude,
            longitude=request.longitude,
            horizon_days=7,
        )
    )
    answer = result.explanation
    return AgentResponse(
        intent=intent,
        tool_calls=[f"run_simulation:{scenario.value}", "explain_allocation"],
        answer=answer,
        result=result.model_dump(mode="json"),
    )
