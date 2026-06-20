const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

async function apiRequest(path, options = {}) {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 12000);
  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      signal: controller.signal,
      headers: { "Content-Type": "application/json", ...options.headers },
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = data.detail ?? data.error;
      throw new Error(detail?.message ?? detail?.code ?? "RainAI API request failed");
    }
    return data;
  } catch (error) {
    if (error.name === "AbortError") throw new Error("RainAI API timed out");
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }
}

export function runSimulation(scenario) {
  return apiRequest("/api/simulate", {
    method: "POST",
    body: JSON.stringify({ scenario, latitude: 52.52, longitude: 13.41, horizon_days: 7 }),
  });
}

export function queryAgent(message) {
  return apiRequest("/api/agent/query", {
    method: "POST",
    body: JSON.stringify({ message, latitude: 52.52, longitude: 13.41 }),
  });
}

export function createContribution({ liters, scenario }) {
  return apiRequest("/api/contributions", {
    method: "POST",
    body: JSON.stringify({
      source_id: "demo-house-001",
      requested_liters: liters,
      water_quality: "non_potable",
      scenario,
    }),
  });
}

export function verifyContribution(contributionId, liters) {
  return apiRequest(`/api/contributions/${contributionId}/verify`, {
    method: "POST",
    body: JSON.stringify({
      sensor_reading_liters: liters,
      verified_water_quality: "non_potable",
    }),
  });
}
