import { beforeEach, describe, expect, it, vi } from 'vitest'
import { useAuthStore } from './authStore'
import { queryClient } from '../api/queryClient'

const user = {
  id: 'u1',
  username: 'alice',
  email: 'alice@example.com',
  is_active: true,
  created_at: '2026-01-01T00:00:00',
}

describe('authStore.logout', () => {
  beforeEach(() => {
    localStorage.clear()
    sessionStorage.clear()
    queryClient.clear()
    useAuthStore.getState().setTokens('access', 'refresh')
    useAuthStore.getState().setUser(user)
    queryClient.setQueryData(['profile'], { data: user })
    queryClient.setQueryData(['statistics'], { data: { total_predictions: 3 } })
    queryClient.setQueryData(['predictions'], { data: { items: [{ id: 'p1' }] } })
    sessionStorage.setItem('draft', 'x')
  })

  it('clears tokens, stored profile, session storage and cached server data', () => {
    useAuthStore.getState().logout()

    const state = useAuthStore.getState()
    expect(state.isAuthenticated).toBe(false)
    expect(state.user).toBeNull()
    expect(state.accessToken).toBeNull()
    expect(state.refreshToken).toBeNull()

    expect(localStorage.getItem('accessToken')).toBeNull()
    expect(localStorage.getItem('refreshToken')).toBeNull()
    expect(localStorage.getItem('user')).toBeNull()
    expect(sessionStorage.length).toBe(0)

    expect(queryClient.getQueryData(['profile'])).toBeUndefined()
    expect(queryClient.getQueryData(['statistics'])).toBeUndefined()
    expect(queryClient.getQueryData(['predictions'])).toBeUndefined()
    expect(queryClient.getQueryCache().getAll()).toHaveLength(0)
  })

  it('does not restore the session after reload once logged out', () => {
    useAuthStore.getState().logout()
    useAuthStore.getState().hydrate()
    expect(useAuthStore.getState().isAuthenticated).toBe(false)
  })
})

describe('authStore session restore on page load', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.resetModules()
  })

  it('is logged in before the first render when a session is saved', async () => {
    localStorage.setItem('accessToken', 'access')
    localStorage.setItem('refreshToken', 'refresh')
    localStorage.setItem('user', JSON.stringify(user))

    // Fresh module = what a page reload does. No hydrate() call needed.
    const { useAuthStore: freshStore } = await import('./authStore')
    const state = freshStore.getState()
    expect(state.isAuthenticated).toBe(true)
    expect(state.user?.username).toBe('alice')
  })

  it('starts logged out when the saved user data is corrupt', async () => {
    localStorage.setItem('accessToken', 'access')
    localStorage.setItem('refreshToken', 'refresh')
    localStorage.setItem('user', '{not json')

    const { useAuthStore: freshStore } = await import('./authStore')
    expect(freshStore.getState().isAuthenticated).toBe(false)
  })
})
