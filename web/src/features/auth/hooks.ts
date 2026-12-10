import { useQueryClient } from '@tanstack/react-query'
import { useNavigate } from '@tanstack/react-router'
import {
  getGetMeQueryKey,
  getGetMeQueryOptions,
  useGetMe,
  useLogIn,
  useLogOut,
  useSignUp,
} from '@/shared/api/generated/auth/auth'
import type { MeOut } from '@/shared/api/generated/model'

/** Opções da query de sessão. Os guards de rota usam isto no `beforeLoad`. */
export const meQueryOptions = () => getGetMeQueryOptions({ query: { retry: false } })

export function useMe() {
  return useGetMe({ query: { retry: false, staleTime: 60_000 } })
}

function useAfterAuth() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  return async (me: MeOut) => {
    queryClient.setQueryData(getGetMeQueryKey(), me)
    if (me.consent_required) return navigate({ to: '/onboarding' })
    if (!me.onboarding_complete) return navigate({ to: '/onboarding/etapa' })
    return navigate({ to: '/hoje' })
  }
}

export function useSignUpMutation() {
  const afterAuth = useAfterAuth()
  return useSignUp({ mutation: { onSuccess: afterAuth } })
}

export function useLogInMutation() {
  const afterAuth = useAfterAuth()
  return useLogIn({ mutation: { onSuccess: afterAuth } })
}

export function useLogOutMutation() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  return useLogOut({
    mutation: {
      onSuccess: async () => {
        // Nada de dado de saúde fica em memória depois do logout.
        queryClient.clear()
        await navigate({ to: '/' })
      },
    },
  })
}
