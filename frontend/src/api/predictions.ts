import client from './client'

export interface PredictionHistoryItem {
  id: string
  predicted_disease: string
  confidence_score: number
  created_at: string
}

export interface PredictionHistoryPage {
  items: PredictionHistoryItem[]
  total: number
  skip: number
  limit: number
}

export const predictionsAPI = {
  upload: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return client.post('/api/v1/predictions/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  getHistory: (skip = 0, limit = 20) =>
    client.get<PredictionHistoryPage>(`/api/v1/predictions/history?skip=${skip}&limit=${limit}`),

  getPrediction: (id: string) =>
    client.get(`/api/v1/predictions/${id}`),

  deletePrediction: (id: string) =>
    client.delete(`/api/v1/predictions/${id}`),

  getStatistics: () =>
    client.get('/api/v1/predictions/stats/overview'),

  healthCheck: () =>
    client.get('/api/v1/predictions/health'),
}
