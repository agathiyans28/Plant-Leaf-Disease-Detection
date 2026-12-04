import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

export default function Navbar() {
  const navigate = useNavigate()
  const logout = useAuthStore((s) => s.logout)

  return (
    <nav className="bg-white shadow">
      <div className="max-w-6xl mx-auto px-4 py-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-green-600 cursor-pointer" onClick={() => navigate('/dashboard')}>
          🌿 Plant Leaf
        </h1>
        <div className="flex gap-4">
          <button onClick={() => navigate('/dashboard')} className="hover:text-green-600">Dashboard</button>
          <button onClick={() => navigate('/upload')} className="hover:text-green-600">Upload</button>
          <button onClick={() => navigate('/history')} className="hover:text-green-600">History</button>
          <button onClick={() => navigate('/profile')} className="hover:text-green-600">Profile</button>
          <button
            onClick={() => {
              logout()
              navigate('/login')
            }}
            className="bg-red-600 text-white px-4 py-1 rounded hover:bg-red-700"
          >
            Logout
          </button>
        </div>
      </div>
    </nav>
  )
}
