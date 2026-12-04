import client from './client'

export const authAPI = {
  register: (data: { username: string; email: string; password: string; full_name?: string }) =>
    client.post('/api/v1/auth/register', data),

  login: (data: { email: string; password: string }) =>
    client.post('/api/v1/auth/login', data),

  refreshToken: (refreshToken: string) =>
    client.post('/api/v1/auth/refresh', { refresh_token: refreshToken }),

  getProfile: () =>
    client.get('/api/v1/auth/me'),

  logout: () =>
    client.post('/api/v1/auth/logout'),
}
