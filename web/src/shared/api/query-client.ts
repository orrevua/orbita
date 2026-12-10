import { QueryClient } from '@tanstack/react-query'
import { ApiError } from './fetcher'

/**
 * Nada de dado de saúde é persistido: o cache vive só em memória.
 * Sem persister, sem localStorage, sem IndexedDB (LGPD, seção 4 da spec).
 */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      gcTime: 5 * 60_000,
      refetchOnWindowFocus: false,
      retry: (failureCount, error) => {
        if (error instanceof ApiError && error.status < 500) return false
        return failureCount < 2
      },
    },
  },
})
