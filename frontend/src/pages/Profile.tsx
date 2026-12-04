import { useAuthStore } from '../store/authStore'
import { useNavigate } from 'react-router-dom'
import { useMutation, useQuery } from '@tanstack/react-query'
import { toast } from 'sonner'
import { userAPI } from '../api/user'
import Navbar from '../components/Navbar'

export default function Profile() {
  const navigate = useNavigate()
  // const user = useAuthStore((s) => s.user)

  const { data } = useQuery({
    queryKey: ['profile'],
    queryFn: () => userAPI.getProfile(),
  })
  const user = data?.data
  
  const logout = useAuthStore((s) => s.logout)

  const deleteAccountMutation = useMutation({
    mutationFn: userAPI.deleteAccount,
    onSuccess: () => {
      toast.success('Account deleted')
      logout()
      navigate('/login')
    },
  })

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-2xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8">Profile</h1>

        <div className="bg-white rounded-lg shadow p-8">
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700">Username</label>
            <p className="text-lg font-semibold">{user?.username}</p>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700">Email</label>
            <p className="text-lg font-semibold">{user?.email}</p>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700">Full Name</label>
            <p className="text-lg font-semibold">{user?.full_name || 'Not set'}</p>
          </div>

          <div className="border-t pt-6">
            <button
              onClick={() => logout()}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 rounded-lg mb-4"
            >
              Logout
            </button>

            <button
              onClick={() => deleteAccountMutation.mutate()}
              disabled={deleteAccountMutation.isPending}
              className="w-full bg-red-600 hover:bg-red-700 text-white font-semibold py-2 rounded-lg"
            >
              {deleteAccountMutation.isPending ? 'Deleting...' : 'Delete Account'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
