import { useQueryClient } from '@tanstack/react-query'
import { getGetMeQueryKey } from '@/shared/api/generated/auth/auth'
import {
  getGetLifeStageHistoryQueryKey,
  getGetProfileQueryKey,
  useChangeLifeStage,
  useGetLifeStageHistory,
  useGetProfile,
  useUpdateProfile,
} from '@/shared/api/generated/profile/profile'
import type { LifeStageChangeOut } from '@/shared/api/generated/model'

export function useProfileQuery() {
  return useGetProfile()
}

export function useLifeStageHistory() {
  return useGetLifeStageHistory()
}

export function useUpdateProfileMutation() {
  const queryClient = useQueryClient()
  return useUpdateProfile({
    mutation: {
      onSuccess: (profile) => queryClient.setQueryData(getGetProfileQueryKey(), profile),
    },
  })
}

export function useChangeLifeStageMutation(onChanged: (result: LifeStageChangeOut) => void) {
  const queryClient = useQueryClient()
  return useChangeLifeStage({
    mutation: {
      onSuccess: async (result) => {
        await Promise.all([
          queryClient.invalidateQueries({ queryKey: getGetProfileQueryKey() }),
          queryClient.invalidateQueries({ queryKey: getGetLifeStageHistoryQueryKey() }),
          queryClient.invalidateQueries({ queryKey: getGetMeQueryKey() }),
        ])
        onChanged(result)
      },
    },
  })
}
