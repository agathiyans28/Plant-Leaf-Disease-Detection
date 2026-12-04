import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { predictionsAPI } from '../api/predictions'
import Navbar from '../components/Navbar'

export default function History() {
  const queryClient = useQueryClient()
  const { data } = useQuery({
    queryKey: ['predictions'],
    queryFn: () => predictionsAPI.getHistory(),
  })

  const deleteMutation = useMutation({
    mutationFn: predictionsAPI.deletePrediction,
    onSuccess: () => {
      toast.success('Prediction deleted')
      queryClient.invalidateQueries({ queryKey: ['predictions'] })
    },
  })

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-4xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8">Prediction History</h1>

        <div className="bg-white rounded-lg shadow overflow-hidden">
          {data?.data?.items?.length === 0 ? (
            <p className="p-8 text-center text-gray-600">No predictions yet</p>
          ) : (
            <div className="divide-y">
              {data?.data?.items?.map((item) => (
                <div key={item.id} className="p-6 flex justify-between items-center hover:bg-gray-50">
                  <div>
                    <p className="font-semibold">{item.predicted_disease}</p>
                    <p className="text-sm text-gray-600">{(item.confidence_score * 100).toFixed(2)}% confidence</p>
                    <p className="text-xs text-gray-500">{new Date(item.created_at).toLocaleString()}</p>
                  </div>
                  <button
                    onClick={() => deleteMutation.mutate(item.id)}
                    className="px-4 py-2 bg-red-100 text-red-600 rounded hover:bg-red-200"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
