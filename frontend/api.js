// Future FastAPI adapter seam. No network requests are made by the current browser demo.
// When a backend is available, route page-level data access through this module.
export const API_ROUTES = Object.freeze({
  uploadDataset: '/api/v1/datasets/upload',
  datasets: '/api/v1/datasets',
  datasetStatus: id => `/api/v1/datasets/${encodeURIComponent(id)}/status`,
  runAnalysis: '/api/v1/analysis/run',
  incidents: '/api/v1/incidents',
  incident: id => `/api/v1/incidents/${encodeURIComponent(id)}`,
  timeline: id => `/api/v1/incidents/${encodeURIComponent(id)}/timeline`,
  evidence: id => `/api/v1/incidents/${encodeURIComponent(id)}/evidence`,
  dashboardStats: '/api/v1/dashboard/stats'
});
export async function apiRequest(path, options = {}) {
  const response = await fetch(path, { ...options, headers: { Accept: 'application/json', ...options.headers } });
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json();
}
