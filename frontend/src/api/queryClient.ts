import { QueryClient } from '@tanstack/react-query'

// Shared instance so non-React code (e.g. the auth store) can clear cached user data.
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: { staleTime: 1000 * 60 * 5, gcTime: 1000 * 60 * 10 },
  },
})
