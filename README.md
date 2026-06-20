# RainAI Demo MVP

RainAI is a full-stack decision-support prototype for climate-resilient community water allocation. It combines live weather with a deterministic fallback, transparent supply and demand forecasts, WPI prioritization, constrained linear optimization, a safe Agent orchestrator, and verified RainPoints contributions.

Repository: [fdh-fdh/RainAI](https://github.com/fdh-fdh/RainAI/)

## Architecture

```text
React website :5173
       ↓ JSON
FastAPI :8000
       ↓
Weather provider → Scenario rules → Supply / Demand
       ↓
WPI → SciPy optimizer → Grounded explanation
       ↓
Agent / Contribution verification / RainPoints
```

The LLM-style Agent never invents allocations. It orchestrates deterministic tools and explains their outputs.

## First-Time Setup

Backend:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Frontend:

```bash
cd website
npm install
```

## Start the Complete Demo

From the repository root:

```bash
scripts/start-demo.sh
```

Open:

- Frontend: `http://127.0.0.1:5173`
- API: `http://127.0.0.1:8000`
- Interactive API docs: `http://127.0.0.1:8000/docs`

Press `Ctrl+C` to stop both servers.

Alternatively, run the services in separate terminals:

```bash
cd backend
.venv/bin/uvicorn app.main:app --reload --port 8000
```

```bash
cd website
npm run dev
```

## Demo Paths

### Normal

Select `Normal`. RainAI loads the weather baseline, forecasts sufficient supply, calculates WPI, and returns a high-coverage allocation.

### Drought

Select `Drought`. RainAI reduces rainfall and storage, increases heat-driven demand, recalculates WPI, preserves the emergency reserve, and optimizes the remaining water.

### Contribution

Under drought conditions, contribute water in the RainPoints chapter. The backend creates a pending contribution, verifies the simulated sensor reading, prevents duplicate rewards, issues RainPoints, and adds verified litres to the next supply calculation.

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Backend readiness |
| `POST /api/simulate` | Forecast, prioritize, optimize, explain |
| `POST /api/agent/query` | Natural-language scenario orchestration |
| `POST /api/contributions` | Create pending contribution |
| `POST /api/contributions/{id}/verify` | Verify volume and issue RainPoints |

The complete request and response contract is in [docs/api-contract.md](docs/api-contract.md).

## Project Structure

```text
RainAI/
├── backend/
│   ├── app/
│   │   ├── agent.py
│   │   ├── contributions.py
│   │   ├── forecasting.py
│   │   ├── optimizer.py
│   │   ├── rainpoints.py
│   │   ├── scenarios.py
│   │   ├── simulation.py
│   │   ├── weather_provider.py
│   │   └── wpi.py
│   ├── data/
│   └── tests/
├── docs/
│   └── api-contract.md
├── scripts/
│   └── start-demo.sh
└── website/
    ├── src/api/client.js
    ├── src/App.jsx
    └── src/styles.css
```

## Decision Pipeline

```text
run_simulation()
  ├── get_weather_context()
  ├── forecast_supply()
  ├── forecast_demands()
  ├── calculate_scarcity()
  ├── calculate_all_wpi()
  ├── optimize_allocation()
  └── generate_explanation()
```

The optimizer enforces:

- Allocation cannot exceed available water minus emergency reserve.
- Destination allocation cannot exceed demand.
- Safety minimums are hard constraints.
- Water quality must be compatible.
- Impossible minimums return `infeasible` instead of a fabricated plan.

## Tests

```bash
backend/.venv/bin/pytest -q backend/tests
npm --prefix website run build
```

The backend suite covers forecasting, WPI bounds, water balance, reserves, infeasibility, water quality, contribution verification, and duplicate reward prevention.

## Branch Responsibilities

- `contracts/api-v1`: API contract
- `backend/api-foundation`: FastAPI foundation
- `backend/decision-engine`: weather, forecasts, WPI, optimizer
- `backend/contribution-rainpoints`: contribution state and rewards
- `backend/agent-orchestrator`: safe Agent tool orchestration
- `frontend/api-integration`: frontend API state and rendering
- `qa/e2e-demo`: tests, startup, and rehearsal
- `integration/demo-mvp`: reviewed integration target

## MVP Boundaries

The Demo uses a fixed Berlin community dataset and an in-memory contribution repository. It does not include production IoT authentication, utility billing, a database, physical infrastructure control, or a trained meteorological model. Open-Meteo supplies the baseline forecast; deterministic fixtures keep the Demo available offline.
