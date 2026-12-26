import { useParams, Link } from 'react-router-dom'

export default function IncidentDetail() {
  const { id } = useParams<{ id: string }>()

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h2 className="text-2xl font-bold">Incident Details</h2>
          <p className="text-gray-600 mt-1">{id ? `Investigating incident ${id}` : 'Incident not found'}</p>
        </div>
        <Link to="/incidents" className="text-indigo-600 hover:underline">
          &larr; Back to incidents
        </Link>
      </div>

      <div className="bg-white p-5 rounded-lg shadow border border-gray-100 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="col-span-1">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Risk Score</p>
          <p className="text-3xl font-bold">-</p>
        </div>
        <div className="col-span-1">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Severity</p>
          <p className="text-2xl font-bold text-gray-600">-</p>
        </div>
        <div className="col-span-1">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Events</p>
          <p className="text-2xl font-bold">-</p>
        </div>
      </div>

      <div className="bg-white p-5 rounded-lg shadow border border-gray-100">
        <h3 className="text-sm font-semibold mb-4">Attack Timeline</h3>
        <p className="text-sm text-gray-500">Timeline events appear here after correlation.</p>
      </div>

      <div className="bg-white p-5 rounded-lg shadow border border-gray-100">
        <h3 className="text-sm font-semibold mb-4">Supporting Evidence</h3>
        <p className="text-sm text-gray-500">Evidence explaining this incident grouping appears here.</p>
      </div>
    </div>
  )
}
