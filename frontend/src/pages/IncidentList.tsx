import { Link } from 'react-router-dom'

type Incident = {
  id: string
  title: string
  risk_score: number
  severity: string
  status: string
  event_count: number
  first_seen: string
  last_seen: string
}

const SEVERITY_COLORS: Record<string, string> = {
  critical: 'bg-red-100 text-red-700',
  high: 'bg-orange-100 text-orange-700',
  medium: 'bg-yellow-100 text-yellow-700',
  low: 'bg-green-100 text-green-700',
}

const MOCK: Incident[] = []

export default function IncidentList() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Incidents</h2>
        <p className="text-gray-600 mt-1">
          Prioritised, explainable attack stories generated from correlated alerts.
        </p>
      </div>

      <div className="bg-white rounded-lg shadow border border-gray-100 overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-gray-50 border-b border-gray-100">
              <th className="px-6 py-3 text-sm font-semibold text-gray-600">ID</th>
              <th className="px-6 py-3 text-sm font-semibold text-gray-600">Title</th>
              <th className="px-6 py-3 text-sm font-semibold text-gray-600">Risk Score</th>
              <th className="px-6 py-3 text-sm font-semibold text-gray-600">Severity</th>
              <th className="px-6 py-3 text-sm font-semibold text-gray-600">Events</th>
              <th className="px-6 py-3 text-sm font-semibold text-gray-600">First Seen</th>
              <th className="px-6 py-3 text-sm font-semibold text-gray-600 text-right">Status</th>
            </tr>
          </thead>
          <tbody>
            {MOCK.length === 0 ? (
              <tr>
                <td colSpan={7} className="px-6 py-8 text-center text-gray-500">
                  No incidents yet. Upload a dataset to generate incidents.
                </td>
              </tr>
            ) : (
              MOCK.map((inc) => (
                <tr key={inc.id} className="border-b border-gray-50 hover:bg-gray-50">
                  <td className="px-6 py-4 font-mono text-sm">{inc.id}</td>
                  <td className="px-6 py-4">
                    <Link to={`/incidents/${inc.id}`} className="text-indigo-600 hover:underline font-medium">
                      {inc.title}
                    </Link>
                  </td>
                  <td className="px-6 py-4 text-sm font-bold">{inc.risk_score}</td>
                  <td className="px-6 py-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${SEVERITY_COLORS[inc.severity]}`}>
                      {inc.severity}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm">{inc.event_count}</td>
                  <td className="px-6 py-4 text-sm text-gray-600">{inc.first_seen}</td>
                  <td className="px-6 py-4 text-sm text-right text-gray-600">{inc.status}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
