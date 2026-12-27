// Future FastAPI adapter seam. No network requests are made by the current browser demo.
// When a backend is available, route page-level data access through this module.
export const API_ROUTES = Object.freeze({
  uploadDataset: '/api/datasets/upload',
  datasets: '/api/datasets',
  datasetStatus: id => `/api/datasets/${encodeURIComponent(id)}/status`,
  runAnalysis: '/api/analysis/run',
  incidents: '/api/incidents',
  incident: id => `/api/incidents/${encodeURIComponent(id)}`,
  timeline: id => `/api/incidents/${encodeURIComponent(id)}/timeline`,
  dashboardStats: '/api/dashboard/stats'
});
export async function apiRequest(path, options = {}) {
  const response = await fetch(path, { ...options, headers: { Accept: 'application/json', ...options.headers } });
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json();
}
