import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { Link } from 'react-router-dom'

type Stat = {
  name: string
  value: string | number
  label: string
  color: string
}

const COLORS = ['#4f46e5', '#10b981', '#f59e0b', '#ef4444']

export default function Dashboard() {
  const stats: Stat[] = [
    { name: 'total_alerts', value: '-', label: 'Total Alerts', color: COLORS[0] },
    { name: 'total_incidents', value: '-', label: 'Total Incidents', color: COLORS[1] },
    { name: 'critical_incidents', value: '-', label: 'Critical', color: COLORS[3] },
    { name: 'high_incidents', value: '-', label: 'High', color: COLORS[2] },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Dashboard</h2>
        <p className="text-gray-600 mt-1">
          Security incident overview. Upload a CIC-IDS2017 dataset to populate.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((s) => (
          <div key={s.name} className="bg-white p-5 rounded-lg shadow border border-gray-100">
            <p className="text-sm text-gray-500">{s.label}</p>
            <p className="text-2xl font-bold mt-1">{s.value}</p>
          </div>
        ))}
      </div>

      <div className="bg-white p-5 rounded-lg shadow border border-gray-100">
        <h3 className="text-sm font-semibold mb-4">Incidents by Severity</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={[]}>
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#4f46e5" radius={[4, 4, 0, 0]}>
                {stats.map((s, i) => (
                  <Cell key={`cell-${i}`} fill={s.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white p-5 rounded-lg shadow border border-gray-100">
        <h3 className="text-sm font-semibold mb-4">Recent Incidents</h3>
        <p className="text-sm text-gray-500">No incidents yet. Upload a dataset to generate incidents.</p>
        <div className="mt-4">
          <Link to="/upload" className="text-indigo-600 hover:underline font-medium">
            Upload dataset &rarr;
          </Link>
        </div>
      </div>
    </div>
  )
}
