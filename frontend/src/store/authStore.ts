import { create } from 'zustand'
import { queryClient } from '../api/queryClient'

const AUTH_STORAGE_KEYS = ['accessToken', 'refreshToken', 'user']

interface User {
  id: string
  username: string
  email: string
  full_name?: string
  is_active: boolean
  created_at: string
}

interface AuthState {
  user: User | null
  accessToken: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  setUser: (user: User) => void
  setTokens: (accessToken: string, refreshToken: string) => void
  logout: () => void
  hydrate: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  accessToken: null,
  refreshToken: null,
  isAuthenticated: false,

  setUser: (user: User) => {
    localStorage.setItem('user', JSON.stringify(user))
    set({ user })
  },

  setTokens: (accessToken: string, refreshToken: string) => {
    localStorage.setItem('accessToken', accessToken)
    localStorage.setItem('refreshToken', refreshToken)
    set({ accessToken, refreshToken, isAuthenticated: true })
  },

  logout: () => {
    // Drop persisted credentials and profile.
    AUTH_STORAGE_KEYS.forEach((key) => localStorage.removeItem(key))
    sessionStorage.clear()

    // Drop cached server data (profile, statistics, prediction history) so the
    // next user to log in on this browser never sees the previous user's data.
    // cancelQueries stops in-flight requests from repopulating the cache.
    queryClient.cancelQueries()
    queryClient.clear()

    set({ user: null, accessToken: null, refreshToken: null, isAuthenticated: false })
  },

  hydrate: () => {
    const accessToken = localStorage.getItem('accessToken')
    const refreshToken = localStorage.getItem('refreshToken')
    const userJson = localStorage.getItem('user')

    if (accessToken && refreshToken) {
      const user = userJson ? JSON.parse(userJson) : null
      set({
        accessToken,
        refreshToken,
        user,
        isAuthenticated: true,
      })
    }
  },
}))
