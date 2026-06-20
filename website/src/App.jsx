import { useEffect, useState } from "react";
import {
  Background,
  Controls,
  Handle,
  MarkerType,
  MiniMap,
  Position,
  ReactFlow,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import {
  createContribution,
  queryAgent,
  runSimulation,
  verifyContribution,
} from "./api/client.js";

const SCENARIOS = {
  normal: {
    label: "Normal",
    supply: 82,
    demand: 54,
    risk: "LOW",
    multiplier: 1,
    allocations: [92, 80, 74],
  },
  drought: {
    label: "Drought",
    supply: 24,
    demand: 91,
    risk: "CRITICAL",
    multiplier: 5,
    allocations: [100, 78, 48],
  },
  storm: {
    label: "Storm",
    supply: 96,
    demand: 42,
    risk: "WATCH",
    multiplier: 2,
    allocations: [94, 88, 82],
  },
};

const CHAPTERS = ["Home", "Concept", "Engine", "System", "RainPoints", "Impact", "Team"];

const ARCHITECTURE_NODES = [
  { id: "weather", type: "rainNode", position: { x: 0, y: 20 }, data: { group: "Data", label: "Weather", note: "Rain · heat · drought" } },
  { id: "water", type: "rainNode", position: { x: 0, y: 170 }, data: { group: "Data", label: "Water state", note: "Storage · quality · sensors" } },
  { id: "community", type: "rainNode", position: { x: 0, y: 320 }, data: { group: "Data", label: "Community", note: "Demand · vulnerability" } },
  { id: "policy", type: "rainNode", position: { x: 0, y: 470 }, data: { group: "Rules", label: "Policy", note: "Safety minimums · reserve" } },
  { id: "scenario", type: "rainNode", position: { x: 300, y: 20 }, data: { group: "Model", label: "Scenario", note: "Normal · storm · drought", tone: "model" } },
  { id: "supply", type: "rainNode", position: { x: 300, y: 170 }, data: { group: "Forecast", label: "Supply", note: "Available water", tone: "model" } },
  { id: "demand", type: "rainNode", position: { x: 300, y: 320 }, data: { group: "Forecast", label: "Demand", note: "Destination needs", tone: "model" } },
  { id: "wpi", type: "rainNode", position: { x: 300, y: 470 }, data: { group: "Priority", label: "WPI", note: "Urgency · equity · risk", tone: "model" } },
  { id: "optimizer", type: "rainNode", position: { x: 610, y: 245 }, data: { group: "Decision", label: "Optimizer", note: "Feasible allocation", tone: "decision" } },
  { id: "plan", type: "rainNode", position: { x: 900, y: 130 }, data: { group: "Output", label: "Allocation plan", note: "Litres · coverage · alerts", tone: "decision" } },
  { id: "agent", type: "rainNode", position: { x: 900, y: 350 }, data: { group: "Interface", label: "LLM agent", note: "Grounded explanation", tone: "agent" } },
  { id: "dashboard", type: "rainNode", position: { x: 1200, y: 235 }, data: { group: "Experience", label: "Dashboard", note: "Inspect · compare · approve", tone: "agent" } },
  { id: "offer", type: "rainNode", position: { x: 1200, y: 500 }, data: { group: "Community", label: "Contribution", note: "Offer surplus water", tone: "points" } },
  { id: "verify", type: "rainNode", position: { x: 900, y: 600 }, data: { group: "Verification", label: "Sensor check", note: "Confirm transferred litres", tone: "points" } },
  { id: "points", type: "rainNode", position: { x: 600, y: 600 }, data: { group: "Incentive", label: "RainPoints", note: "Dynamic local rewards", tone: "points" } },
];

const edge = (id, source, target, extra = {}) => ({
  id,
  source,
  target,
  type: "smoothstep",
  markerEnd: { type: MarkerType.ArrowClosed, width: 16, height: 16 },
  ...extra,
});

const ARCHITECTURE_EDGES = [
  edge("weather-scenario", "weather", "scenario"),
  edge("water-supply", "water", "supply"),
  edge("community-demand", "community", "demand"),
  edge("weather-supply", "weather", "supply"),
  edge("scenario-supply", "scenario", "supply"),
  edge("scenario-demand", "scenario", "demand"),
  edge("scenario-wpi", "scenario", "wpi"),
  edge("water-wpi", "water", "wpi"),
  edge("community-wpi", "community", "wpi"),
  edge("supply-optimizer", "supply", "optimizer"),
  edge("demand-optimizer", "demand", "optimizer"),
  edge("wpi-optimizer", "wpi", "optimizer"),
  edge("policy-optimizer", "policy", "optimizer"),
  edge("optimizer-plan", "optimizer", "plan"),
  edge("plan-agent", "plan", "agent"),
  edge("plan-dashboard", "plan", "dashboard"),
  edge("agent-dashboard", "agent", "dashboard"),
  edge("dashboard-offer", "dashboard", "offer", { className: "incentive-edge" }),
  edge("offer-verify", "offer", "verify", { className: "incentive-edge" }),
  edge("verify-points", "verify", "points", { className: "incentive-edge" }),
  edge("points-dashboard", "points", "dashboard", { className: "incentive-edge" }),
  edge("verify-water", "verify", "water", { className: "feedback-edge" }),
];

const NODE_TYPES = { rainNode: ArchitectureNode };

export function App() {
  const [scenarioKey, setScenarioKey] = useState("drought");
  const [contribution, setContribution] = useState(1000);
  const [contributionStatus, setContributionStatus] = useState("idle");
  const [contributionResult, setContributionResult] = useState(null);
  const [contributionError, setContributionError] = useState("");
  const [simulation, setSimulation] = useState(null);
  const [simulationStatus, setSimulationStatus] = useState("loading");
  const [simulationError, setSimulationError] = useState("");
  const [agentQuestion, setAgentQuestion] = useState("Why does the hospital receive more water?");
  const [agentStatus, setAgentStatus] = useState("idle");
  const [agentAnswer, setAgentAnswer] = useState("");
  const [activeSection, setActiveSection] = useState(0);
  const [menuOpen, setMenuOpen] = useState(false);
  const scenario = SCENARIOS[scenarioKey];
  const resultDestinations = simulation?.destinations ?? [
    { name: "Hospital", coverage: scenario.allocations[0] / 100, wpi: 0.92 },
    { name: "School", coverage: scenario.allocations[1] / 100, wpi: 0.68 },
    { name: "Homes", coverage: scenario.allocations[2] / 100, wpi: 0.75 },
  ];
  const maximumWpi = Math.max(...resultDestinations.map((item) => item.wpi ?? 0));
  const points = contributionResult?.points_issued ?? 0;
  const verified = contributionStatus === "rewarded";

  useEffect(() => {
    const sections = [...document.querySelectorAll("[data-chapter]")];
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
        if (visible) setActiveSection(Number(visible.target.dataset.chapter));
      },
      { threshold: [0.35, 0.6, 0.85] },
    );

    sections.forEach((section) => observer.observe(section));
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    setContributionStatus("idle");
    setContributionResult(null);
    setContributionError("");
  }, [contribution, scenarioKey]);

  useEffect(() => {
    let cancelled = false;
    setSimulationStatus("loading");
    setSimulationError("");
    runSimulation(scenarioKey)
      .then((result) => {
        if (cancelled) return;
        setSimulation(result);
        setSimulationStatus(result.status);
      })
      .catch((error) => {
        if (cancelled) return;
        setSimulationError(error.message);
        setSimulationStatus("error");
      });
    return () => { cancelled = true; };
  }, [scenarioKey]);

  async function handleContribution() {
    setContributionError("");
    setContributionStatus("creating");
    try {
      const pending = await createContribution({ liters: contribution, scenario: scenarioKey });
      setContributionStatus("verifying");
      const rewarded = await verifyContribution(pending.contribution_id, contribution);
      setContributionResult(rewarded);
      setContributionStatus("rewarded");
      const refreshed = await runSimulation(scenarioKey);
      setSimulation(refreshed);
      setSimulationStatus(refreshed.status);
    } catch (error) {
      setContributionError(error.message);
      setContributionStatus("error");
    }
  }

  async function handleAgentSubmit(event) {
    event.preventDefault();
    setAgentStatus("loading");
    setAgentAnswer("");
    try {
      const response = await queryAgent(agentQuestion);
      setAgentAnswer(response.answer);
      if (!Array.isArray(response.result) && response.result?.simulation_id) {
        setSimulation(response.result);
        setSimulationStatus(response.result.status);
      }
      setAgentStatus("complete");
    } catch (error) {
      setAgentAnswer(error.message);
      setAgentStatus("error");
    }
  }

  const goTo = (index) => {
    document.querySelector(`[data-chapter="${index}"]`)?.scrollIntoView({ behavior: "smooth" });
    setMenuOpen(false);
  };

  return (
    <div className="site-shell">
      <header className={`site-header ${activeSection === 0 ? "over-image" : ""}`}>
        <button className="wordmark" onClick={() => goTo(0)} aria-label="Back to RainAI home">
          RainAI<span>.</span>
        </button>
        <button
          className="menu-toggle"
          aria-expanded={menuOpen}
          aria-controls="site-menu"
          onClick={() => setMenuOpen((value) => !value)}
        >
          {menuOpen ? "Close" : "Menu"}
        </button>
        <nav id="site-menu" className={menuOpen ? "open" : ""} aria-label="Main navigation">
          {CHAPTERS.slice(1).map((chapter, index) => (
            <button key={chapter} onClick={() => goTo(index + 1)}>
              {chapter}
            </button>
          ))}
        </nav>
      </header>

      <aside className="chapter-rail" aria-label="Page chapters">
        <span>{String(activeSection + 1).padStart(2, "0")}</span>
        <div className="rail-line"><i style={{ height: `${((activeSection + 1) / CHAPTERS.length) * 100}%` }} /></div>
        <span>{String(CHAPTERS.length).padStart(2, "0")}</span>
      </aside>

      <main>
        <section className="chapter hero" data-chapter="0" aria-label="RainAI introduction">
          <img src="/assets/rainai-community.png" alt="RainAI community water sharing illustration" />
          <h1 className="hero-mobile-title">Every drop.<br />Shared.</h1>
          <button className="scroll-cue" onClick={() => goTo(1)}>Scroll to enter <span>↓</span></button>
        </section>

        <section className="chapter concept" data-chapter="1">
          <p className="eyebrow reveal">01 / The concept</p>
          <h1 className="display reveal">Water arrives.<br />Need follows.</h1>
          <div className="concept-line reveal" aria-label="RainAI process">
            <span>Predict</span><i />
            <span>Prioritize</span><i />
            <span>Allocate</span>
          </div>
          <p className="micro-copy reveal">The intelligence between every drop and every need.</p>
        </section>

        <section className="chapter engine" data-chapter="2">
          <div className="engine-copy">
            <p className="eyebrow">02 / Decision engine</p>
            <h2 className="display">One city.<br />Three futures.</h2>
            <div className="scenario-tabs" role="tablist" aria-label="Climate scenario">
              {Object.entries(SCENARIOS).map(([key, item]) => (
                <button
                  key={key}
                  role="tab"
                  aria-selected={scenarioKey === key}
                  onClick={() => setScenarioKey(key)}
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>

          <div className="decision-panel" aria-live="polite">
            <div className={`engine-status ${simulationStatus}`}>
              {simulationStatus === "loading" && "Calculating live scenario…"}
              {simulationStatus === "error" && `Backend offline — ${simulationError}`}
              {simulationStatus === "infeasible" && "No feasible allocation · human review required"}
              {simulation?.weather && `${simulation.weather.source.replaceAll("_", " ")} · ${simulation.weather.total_precipitation_mm} mm rain`}
            </div>
            <div className="metric-row">
              <Metric label="Supply" value={simulation ? compactLiters(simulation.forecast.available_water_liters) : scenario.supply} suffix={simulation ? "L" : "%"} />
              <Metric label="Demand" value={simulation ? compactLiters(simulation.forecast.total_demand_liters) : scenario.demand} suffix={simulation ? "L" : "%"} />
              <div className="metric risk"><small>Risk</small><strong>{scenario.risk}</strong></div>
            </div>
            <div className="allocation-list">
              {resultDestinations.map((item) => {
                const value = Math.round(item.coverage * 100);
                return (
                <div className="allocation" key={item.name}>
                  <div><span>{item.name}</span><b>{value}%</b></div>
                  <div className="allocation-track"><i style={{ width: `${value}%` }} /></div>
                </div>
              );})}
            </div>
            {simulation?.explanation && <p className="engine-explanation">{simulation.explanation}</p>}
            <form className="agent-form" onSubmit={handleAgentSubmit}>
              <input value={agentQuestion} onChange={(event) => setAgentQuestion(event.target.value)} aria-label="Ask RainAI" />
              <button disabled={agentStatus === "loading"}>{agentStatus === "loading" ? "Thinking" : "Ask RainAI"}</button>
            </form>
            {agentAnswer && <p className={`agent-answer ${agentStatus}`}>{agentAnswer}</p>}
            <div className="engine-stamp"><span>WPI</span><b>{maximumWpi.toFixed(2)}</b></div>
          </div>
        </section>

        <section className="chapter system" data-chapter="3">
          <div className="system-heading">
            <p className="eyebrow">03 / The system</p>
            <h2>One loop.<br />Every drop.</h2>
          </div>
          <div className="system-instruction">Drag to explore · Scroll to zoom</div>
          <div className="system-graph" aria-label="Interactive RainAI system architecture">
            <ReactFlow
              nodes={ARCHITECTURE_NODES}
              edges={ARCHITECTURE_EDGES}
              nodeTypes={NODE_TYPES}
              fitView
              fitViewOptions={{ padding: 0.12 }}
              minZoom={0.35}
              maxZoom={1.65}
              nodesConnectable={false}
              elementsSelectable
              proOptions={{ hideAttribution: true }}
            >
              <Background color="#8ca79f" gap={28} size={1} />
              <MiniMap
                pannable
                zoomable
                nodeColor={(node) => node.data.tone === "points" ? "#93b49f" : node.data.tone === "decision" ? "#d5a875" : "#0b5144"}
                maskColor="rgba(243, 240, 232, 0.72)"
              />
              <Controls showInteractive={false} />
            </ReactFlow>
          </div>
          <ol className="sr-only">
            <li>Weather, water, community, and policy data enter the RainAI models.</li>
            <li>Supply, demand, and WPI feed the constrained optimizer.</li>
            <li>The optimizer produces an allocation plan for the LLM agent and dashboard.</li>
            <li>Verified community contributions create RainPoints and update the water state.</li>
          </ol>
        </section>

        <section className="chapter points" data-chapter="4">
          <div className="points-heading">
            <p className="eyebrow">04 / RainPoints</p>
            <h2 className="display">Share water.<br />Build resilience.</h2>
          </div>

          <div className="contribution-card">
            <div className="card-topline"><span>Your contribution</span><b>{contribution.toLocaleString()} L</b></div>
            <input
              type="range"
              min="100"
              max="3000"
              step="100"
              value={contribution}
              onChange={(event) => setContribution(Number(event.target.value))}
              aria-label="Water contribution in liters"
            />
            <div className="scarcity-line"><span>{scenario.label} multiplier</span><b>× {scenario.multiplier}</b></div>
            <button
              className={`verify-button ${verified ? "verified" : ""}`}
              onClick={handleContribution}
              disabled={["creating", "verifying", "rewarded"].includes(contributionStatus)}
            >
              {contributionStatus === "creating" && "Creating contribution"}
              {contributionStatus === "verifying" && "Verifying sensor reading"}
              {contributionStatus === "rewarded" && "Contribution verified"}
              {["idle", "error"].includes(contributionStatus) && "Verify contribution"}
            </button>
            {contributionError && <p className="contribution-error">{contributionError}</p>}
          </div>

          <div className={`points-total ${verified ? "is-visible" : ""}`} aria-live="polite">
            <span>+</span><b>{verified ? points : 0}</b><small>RainPoints</small>
          </div>
        </section>

        <section className="chapter impact" data-chapter="5">
          <p className="eyebrow">05 / Shared impact</p>
          <h2 className="display">Consumers,<br />now contributors.</h2>
          <div className="impact-grid">
            <Impact value="20k" label="litres ready" />
            <Impact value="03" label="critical sites" />
            <Impact value="1" label="shared reserve" />
          </div>
          <p className="impact-statement">AI finds the need.<br />Community unlocks the supply.</p>
        </section>

        <section className="chapter team" data-chapter="6">
          <p className="eyebrow">06 / The people</p>
          <div className="team-lockup">
            <span>Team</span>
            <h2>stangers</h2>
          </div>
          <div className="member-list" aria-label="Team members">
            <span>Member 01</span>
            <span>Member 02</span>
            <span>Member 03</span>
            <span>Member 04</span>
          </div>
          <a className="github-link" href="https://github.com/fdh-fdh/RainAI/" target="_blank" rel="noreferrer">
            Explore the build <span>↗</span>
          </a>
          <footer><span>RainAI © 2026</span><span>Every drop, intelligently shared.</span></footer>
        </section>
      </main>
    </div>
  );
}

function Metric({ label, value, suffix }) {
  return (
    <div className="metric">
      <small>{label}</small>
      <strong>{value}<em>{suffix}</em></strong>
    </div>
  );
}

function Impact({ value, label }) {
  return <div className="impact-number"><strong>{value}</strong><span>{label}</span></div>;
}

function ArchitectureNode({ data }) {
  return (
    <article className={`architecture-node tone-${data.tone || "data"}`}>
      <Handle type="target" position={Position.Left} />
      <small>{data.group}</small>
      <strong>{data.label}</strong>
      <span>{data.note}</span>
      <Handle type="source" position={Position.Right} />
    </article>
  );
}

function compactLiters(value) {
  if (value >= 1000) return `${(value / 1000).toFixed(1)}k`;
  return Math.round(value).toString();
}
