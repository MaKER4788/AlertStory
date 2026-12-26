/** Minimal API client for AlertStory backend. */

const API_BASE = import.meta.env.VITE_API_BASE || '/api'

async function request(path: string, init?: RequestInit) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`API error ${res.status}: ${text || res.statusText}`)
  }
  return res.json()
}

export const api = {
  getDashboardStats: () => request('/api/v1/dashboard/stats'),
  listIncidents: () => request('/api/v1/incidents'),
  getIncident: (id: string) => request(`/api/v1/incidents/${id}`),
  getIncidentTimeline: (id: string) => request(`/api/v1/incidents/${id}/timeline`),
  getIncidentEvidence: (id: string) => request(`/api/v1/incidents/${id}/evidence`),
  uploadDataset: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return request('/api/v1/datasets/upload', {
      method: 'POST',
      headers: {},
      body: form,
    })
  },
}
