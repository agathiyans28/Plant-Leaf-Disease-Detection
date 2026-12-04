import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { predictionsAPI } from '../api/predictions'
import Navbar from '../components/Navbar'

export default function Dashboard() {
  const navigate = useNavigate()
  const user = useAuthStore((s) => s.user)
  const { data: stats } = useQuery({
    queryKey: ['statistics'],
    queryFn: () => predictionsAPI.getStatistics(),
  })

  const stats_data = stats?.data

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900">Welcome back, {user?.full_name || user?.username}!</h1>
          <p className="text-gray-600 mt-2">Monitor your plant disease predictions and analytics</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Total Predictions</p>
            <p className="text-3xl font-bold text-green-600">{stats_data?.total_predictions || 0}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Unique Diseases</p>
            <p className="text-3xl font-bold text-blue-600">{stats_data?.unique_diseases || 0}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Avg Confidence</p>
            <p className="text-3xl font-bold text-purple-600">{((stats_data?.average_confidence || 0) * 100).toFixed(1)}%</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Uploads</p>
            <p className="text-3xl font-bold text-orange-600">{stats_data?.total_uploads || 0}</p>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <button
            onClick={() => navigate('/upload')}
            className="bg-white rounded-lg shadow p-8 text-center hover:shadow-lg transition cursor-pointer"
          >
            <div className="text-4xl mb-4">📸</div>
            <h2 className="text-xl font-semibold">Upload Image</h2>
            <p className="text-gray-600 mt-2">Analyze a new plant image</p>
          </button>

          <button
            onClick={() => navigate('/history')}
            className="bg-white rounded-lg shadow p-8 text-center hover:shadow-lg transition cursor-pointer"
          >
            <div className="text-4xl mb-4">📋</div>
            <h2 className="text-xl font-semibold">View History</h2>
            <p className="text-gray-600 mt-2">See all past predictions</p>
          </button>
        </div>
      </div>
    </div>
  )
}
