import client from './client'

export const userAPI = {
  getProfile: () =>
    client.get('/api/v1/user/profile'),

  updateProfile: (data: { full_name?: string; username?: string }) =>
    client.put('/api/v1/user/profile', data),

  changePassword: (data: { current_password: string; new_password: string }) =>
    client.post('/api/v1/user/change-password', data),

  deleteAccount: () =>
    client.delete('/api/v1/user/account'),
}
