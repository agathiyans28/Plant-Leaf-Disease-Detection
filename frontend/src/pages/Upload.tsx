import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { predictionsAPI } from '../api/predictions'
import Navbar from '../components/Navbar'

export default function Upload() {
  const [preview, setPreview] = useState<string | null>(null)
  const [file, setFile] = useState<File | null>(null)
  const queryClient = useQueryClient()

  const uploadMutation = useMutation({
    mutationFn: (file: File) => predictionsAPI.upload(file),
    onSuccess: () => {
      toast.success('Prediction successful!')
      // New prediction is saved server-side; refresh history and dashboard stats.
      queryClient.invalidateQueries({ queryKey: ['predictions'] })
      queryClient.invalidateQueries({ queryKey: ['statistics'] })
      setFile(null)
      setPreview(null)
    },
    onError: () => {
      toast.error('Upload failed')
    },
  })

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      setFile(selectedFile)
      const reader = new FileReader()
      reader.onload = (event) => {
        setPreview(event.target?.result as string)
      }
      reader.readAsDataURL(selectedFile)
    }
  }

  const handleSubmit = () => {
    if (file) uploadMutation.mutate(file)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-2xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8">Upload Plant Image</h1>

        <div className="bg-white rounded-lg shadow p-8">
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center cursor-pointer hover:border-green-500 transition">
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              className="hidden"
              id="file-input"
            />
            <label htmlFor="file-input" className="cursor-pointer block">
              <p className="text-4xl mb-2">🌿</p>
              <p className="text-lg font-semibold">Drop your image or click to select</p>
              <p className="text-gray-600">JPG, PNG, GIF (max 10MB)</p>
            </label>
          </div>

          {preview && (
            <div className="mt-8">
              <img src={preview} alt="Preview" className="max-h-96 mx-auto rounded-lg" />
              <button
                onClick={handleSubmit}
                disabled={uploadMutation.isPending}
                className="w-full mt-6 bg-green-600 hover:bg-green-700 text-white font-semibold py-2 rounded-lg"
              >
                {uploadMutation.isPending ? 'Analyzing...' : 'Analyze Image'}
              </button>
            </div>
          )}

          {uploadMutation.data && (
            <div className="mt-8 p-4 bg-green-50 border border-green-200 rounded-lg">
              <h2 className="font-semibold text-lg mb-2">Results</h2>
              <p><strong>Disease:</strong> {uploadMutation.data.data.predicted_disease}</p>
              <p><strong>Confidence:</strong> {(uploadMutation.data.data.confidence_score * 100).toFixed(2)}%</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
