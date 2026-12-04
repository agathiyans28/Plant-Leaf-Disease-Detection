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

type SessionState = Pick<AuthState, 'user' | 'accessToken' | 'refreshToken' | 'isAuthenticated'>

const LOGGED_OUT: SessionState = { user: null, accessToken: null, refreshToken: null, isAuthenticated: false }

/** Read the saved session from localStorage. */
function loadSession(): SessionState {
  try {
    const accessToken = localStorage.getItem('accessToken')
    const refreshToken = localStorage.getItem('refreshToken')
    if (!accessToken || !refreshToken) return LOGGED_OUT

    const userJson = localStorage.getItem('user')
    const user = userJson ? (JSON.parse(userJson) as User) : null
    return { user, accessToken, refreshToken, isAuthenticated: true }
  } catch {
    // Storage unavailable or corrupt user JSON: treat as logged out.
    return LOGGED_OUT
  }
}

export const useAuthStore = create<AuthState>((set) => ({
  // Restore the session synchronously, before the first render. Otherwise a
  // page refresh on a protected route redirects to /login and then /dashboard.
  ...loadSession(),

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

    set(LOGGED_OUT)
  },

  // Re-read the saved session (e.g. after another tab logs in or out).
  hydrate: () => set(loadSession()),
}))
