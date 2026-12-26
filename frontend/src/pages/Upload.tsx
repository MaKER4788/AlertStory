export default function Upload() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Upload Dataset</h2>
        <p className="text-gray-600 mt-1">
          Upload a CIC-IDS2017 CSV file. The backend validates, preprocesses, and
          correlates the records into explainable incidents.
        </p>
      </div>

      <div className="bg-white p-6 rounded-lg shadow border-2 border-dashed border-gray-200 text-center">
        <p className="text-sm text-gray-500 mb-4">Drag &amp; drop a CSV file here, or click to browse</p>
        <input type="file" accept=".csv" className="block text-sm text-gray-600 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100" />
        <p className="mt-3 text-xs text-gray-400">Only CSV files are accepted.</p>
      </div>
    </div>
  )
}
