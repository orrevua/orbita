import { useGetToday } from '@/shared/api/generated/cycles/cycles'

export function useToday() {
  return useGetToday(undefined, { query: { staleTime: 60_000 } })
}
