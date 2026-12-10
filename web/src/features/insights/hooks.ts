import { useGetInsights } from '@/shared/api/generated/insights/insights'

export function useInsights(start?: string, end?: string) {
  return useGetInsights({ start, end }, { query: { staleTime: 60_000 } })
}
