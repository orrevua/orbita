import { useQueryClient } from '@tanstack/react-query'
import { getGetMeQueryKey } from '@/shared/api/generated/auth/auth'
import {
  getGetProfileQueryKey,
  useGetProfile,
  useUpdateProfile,
} from '@/shared/api/generated/profile/profile'

export function useProfile() {
  return useGetProfile()
}

/** Toda etapa do onboarding salva direto no perfil: nada fica só no navegador. */
export function useSaveProfile(onSuccess?: () => void) {
  const queryClient = useQueryClient()
  return useUpdateProfile({
    mutation: {
      onSuccess: async (profile) => {
        queryClient.setQueryData(getGetProfileQueryKey(), profile)
        await queryClient.invalidateQueries({ queryKey: getGetMeQueryKey() })
        onSuccess?.()
      },
    },
  })
}
