import { useQueryClient } from '@tanstack/react-query'
import { getGetCalendarQueryKey, getGetTodayQueryKey } from '@/shared/api/generated/cycles/cycles'
import {
  getGetDailyLogQueryKey,
  getListDailyLogSummariesQueryKey,
  useGetDailyLog,
  useListSymptomsForMyLifeStage,
  useListPainLocations,
  useSaveDailyLog,
} from '@/shared/api/generated/tracking/tracking'
import { ApiError } from '@/shared/api/fetcher'
import type { DailyLogOut } from '@/shared/api/generated/model'

/** O registro do dia. 404 quer dizer "ainda não existe", não erro. */
export function useDailyLog(date: string) {
  return useGetDailyLog(date, {
    query: {
      retry: false,
      // O 404 é esperado: o dia pode simplesmente não ter registro.
      throwOnError: false,
    },
  })
}

export function useLogCatalogs() {
  const symptoms = useListSymptomsForMyLifeStage({ query: { staleTime: 5 * 60_000 } })
  const painLocations = useListPainLocations({ query: { staleTime: 5 * 60_000 } })
  return {
    symptoms: symptoms.data ?? [],
    painLocations: painLocations.data ?? [],
    isPending: symptoms.isPending || painLocations.isPending,
  }
}

export function useSaveDailyLogMutation(date: string, onSaved?: (log: DailyLogOut) => void) {
  const queryClient = useQueryClient()
  return useSaveDailyLog({
    mutation: {
      onSuccess: async (log) => {
        queryClient.setQueryData(getGetDailyLogQueryKey(date), log)
        // O registro muda previsão, calendário e lista: tudo isso recarrega.
        await Promise.all([
          queryClient.invalidateQueries({ queryKey: getGetTodayQueryKey() }),
          queryClient.invalidateQueries({ queryKey: getGetCalendarQueryKey() }),
          queryClient.invalidateQueries({ queryKey: getListDailyLogSummariesQueryKey() }),
        ])
        onSaved?.(log)
      },
    },
  })
}

export function isNotFound(error: unknown): boolean {
  return error instanceof ApiError && error.status === 404
}
