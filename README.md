# RainAI: Hackathon 2026 UED, Essen Germany, Team "Strangers"

<p align="center">
  <img src="assets/CoverPic2.png" alt="RainAI system overview" width="100%">
</p>

<p align="center">
  <b>LLM-powered decision intelligence for climate-resilient water allocation.</b><br>
  Forecast supply. Prioritize needs. Optimize allocation. Explain every decision.
</p>

RainAI combines forecasting models, a transparent Water Priority Index, constrained optimization, and an LLM decision agent. The LLM does not invent allocation numbers: it coordinates trusted tools and turns their results into clear, explainable recommendations for city operators and communities.

## The Problem

Climate change creates both extreme rainfall and water scarcity. Cities may discharge large volumes of rainwater during storms, then face shortages only weeks later.

The central question is:

> **Who should receive water, when, and how much?**

RainAI helps answer that question before a shortage becomes a crisis.

## Hackathon MVP

The Hackathon version demonstrates one complete decision loop:

```text
Simulated city data
        ↓
Select a climate scenario
        ↓
Forecast water supply and demand
        ↓
Calculate the Water Priority Index
        ↓
Optimize water allocation
        ↓
Generate an LLM explanation
        ↓
Display recommendations in the dashboard
        ↓
Request and verify community contributions
        ↓
Issue RainPoints and update available supply
```

Users can select a scenario such as normal conditions, heavy rainfall, or severe drought and see how RainAI changes its allocation plan.

## End-to-End Decision Pipeline

### 1. Collect city data

The MVP uses simulated but realistic inputs:

- Weather forecast: rainfall, temperature, drought risk
- Water network: tank levels, capacity, water quality
- Demand: expected consumption by each destination
- Community context: population and social vulnerability
- Infrastructure: hospitals, schools, homes, parks, and public facilities

### 2. Create a climate scenario

The user chooses a scenario or asks a natural-language question, for example:

> What happens if rainfall falls by 40% over the next seven days?

The LLM converts the request into structured scenario parameters. It does not calculate the final allocation itself.

### 3. Forecast supply and demand

Two specialized forecasting tools estimate:

- **Supply forecast:** water expected from rainfall and current storage
- **Demand forecast:** water required by each destination over the selected period

For the MVP, these tools can use deterministic rules or lightweight statistical models and later be replaced with trained time-series models.

### 4. Calculate the Water Priority Index

Each destination receives a transparent priority score:

```text
WPI =
0.40 × Water Scarcity
+ 0.25 × Infrastructure Importance
+ 0.20 × Social Vulnerability
+ 0.15 × Climate Risk
```

All components are normalized from `0` to `1`. The score is calculated by code so the same inputs always produce the same priority.

### 5. Optimize allocation

The allocation engine finds a feasible distribution plan under constraints:

```text
Maximize:
  demand coverage weighted by WPI

Subject to:
  total allocation ≤ available water
  allocation per destination ≤ forecast demand
  critical facilities receive their safety minimum where possible
  emergency reserve remains above its configured threshold
```

This step should use a numerical optimizer rather than an LLM.

### 6. Explain the decision with an LLM

The LLM decision agent calls the forecasting, WPI, scenario, and optimization tools. It then explains:

- What allocation is recommended
- Why some destinations have higher priority
- Which constraints are active
- What risks remain
- How the result changes under another scenario

### 7. Present the result

The dashboard shows:

- Available water and forecast demand
- Allocation by destination
- Demand coverage percentages
- Water Priority Index scores
- Emergency reserve level
- Risk alerts and a plain-language explanation

## System Architecture

```mermaid
flowchart TB
    User[City operator or resident] --> UI[Dashboard and chat interface]
    UI --> Agent[LLM decision agent]

    subgraph Data[Data layer]
        Weather[Weather and climate data]
        Water[Storage, quality, and sensor data]
        Community[Demand, vulnerability, and infrastructure data]
        Policy[Safety minimums and policy constraints]
    end

    subgraph Models[RainAI decision models]
        Scenario[Scenario simulator]
        Supply[Supply forecast]
        Demand[Demand forecast]
        WPI[Water Priority Index]
        Optimizer[Constrained allocation optimizer]
    end

    Agent -->|structured scenario| Scenario
    Weather --> Scenario
    Water --> Supply
    Scenario --> Supply
    Community --> Demand
    Scenario --> Demand
    Water --> WPI
    Community --> WPI
    Scenario --> WPI
    Supply --> Optimizer
    Demand --> Optimizer
    WPI --> Optimizer
    Policy --> Optimizer

    Optimizer --> Plan[Allocation plan, risks, and active constraints]
    Plan --> Agent
    Agent -->|grounded explanation| UI
    Plan --> UI

    subgraph Incentives[Community contribution loop]
        Offer[Contribution request]
        Verify[Sensor verification]
        Points[Dynamic RainPoints calculation]
        Reward[Water-bill discount or community reward]
        Offer --> Verify --> Points --> Reward
    end

    UI --> Offer
    Verify -->|verified water volume| Water
    Reward --> UI
```

The separation between the LLM and numerical tools keeps the system explainable and prevents unsupported allocation decisions.

## Example Demo

### Input

- Scenario: severe drought and heatwave within 48 hours
- Available water: `20,000 L`
- Required emergency reserve: `2,000 L`

| Destination | Forecast demand | Context |
| --- | ---: | --- |
| Hospital | 8,000 L | Critical infrastructure, low reserves |
| School | 5,000 L | Public service |
| Residential area | 12,000 L | High-vulnerability population |

### RainAI output

| Destination | Allocation | Demand coverage |
| --- | ---: | ---: |
| Hospital | 8,000 L | 100% |
| School | 4,000 L | 80% |
| Residential area | 6,000 L | 50% |
| Emergency reserve | 2,000 L | — |

Example explanation:

> RainAI fully supplies the hospital because it has the highest infrastructure importance and critically low reserves. The remaining water is divided between the school and residential area according to their priority scores while preserving the emergency reserve.

## Community Incentives & Business Model

Most water systems treat citizens only as consumers. RainAI turns them into active participants in climate resilience.

Residents and building operators can contribute verified surplus rainwater to the community reserve. In return, they earn **RainPoints**, which can be exchanged for water-bill discounts or community benefits.

```text
Surplus rainwater contribution
            ↓
Verification by tank sensors
            ↓
Transfer to the community reserve
            ↓
RainPoints issued
            ↓
Water-bill discounts or local rewards
```

RainAI keeps its two scoring systems separate:

| Score | Purpose | Visibility |
| --- | --- | --- |
| **WPI — Water Priority Index** | Helps the allocation engine identify urgent needs | Internal decision signal |
| **RainPoints** | Rewards verified contributions to the community reserve | Visible to participants |

RainPoints use dynamic incentives based on current scarcity:

```text
RainPoints = verified contribution × scarcity multiplier
```

Contributions earn fewer points when reservoirs are full and more during a forecast shortage. The multiplier is published so participants can understand how rewards are calculated. RainPoints never replace minimum human-need or critical-infrastructure protections in the allocation model.

### RainPoints business model

RainPoints creates a three-sided local incentive network:

| Participant | Role | Value received |
| --- | --- | --- |
| Municipalities and water utilities | Buy the RainAI platform and sponsor reward campaigns | Lower emergency-water costs, reduced stormwater pressure, and better resilience data |
| Residents and building operators | Contribute verified surplus rainwater | Water-bill discounts and community rewards |
| Local reward partners | Accept or sponsor RainPoints | Community visibility, customer engagement, and sustainability impact |

```text
Municipality / utility subscription
               ↓
      RainAI platform revenue

Utility resilience budget + partner-sponsored rewards
               ↓
        RainPoints reward pool
               ↓
Verified contributors redeem benefits
```

RainAI generates revenue through:

- **Annual platform subscription:** forecasting, allocation, dashboards, and reporting
- **Per-site fee:** contribution verification and tank integration for each connected building
- **Program management fee:** operation of sponsored RainPoints campaigns
- **Optional analytics:** resilience and impact reports for cities and property portfolios

The reward pool is funded separately by utilities, municipalities, property operators, or local partners. Its budget can come from avoided emergency-water purchases, reduced water waste, and climate-resilience programs. RainPoints are closed-loop reward credits—not a cryptocurrency—and cannot be traded for cash.

> **AI allocation decides where water is needed. Community incentives help make more water available.**

## MVP Success Criteria

The demo is successful when a user can:

1. Select or describe a climate scenario.
2. Run the complete decision pipeline.
3. Inspect forecasts, WPI scores, constraints, and allocations.
4. Receive a clear explanation grounded in calculated results.
5. Contribute surplus water and receive dynamically calculated RainPoints.
6. Compare the recommendation with another scenario.

## Scope

RainAI is a decision-support prototype, not an autonomous controller of physical water infrastructure. Production deployment would require validated sensor data, calibrated forecasting models, local water policy, security controls, and human approval.

---

<p align="center">
  <b>RainAI</b><br>
  Predict. Prioritize. Allocate.
</p>
