import { redirect } from '@tanstack/react-router'
import type { QueryClient } from '@tanstack/react-query'
import { getGetMeQueryOptions } from '@/shared/api/generated/auth/auth'
import type { MeOut } from '@/shared/api/generated/model'
import { ApiError } from '@/shared/api/fetcher'

/**
 * Guards de rota a partir de `GET /me` (cacheado).
 * Ficam aqui para que todo grupo de rota use exatamente a mesma regra.
 */
export async function loadMe(queryClient: QueryClient): Promise<MeOut | null> {
  try {
    // `revalidateIfStale`: depois de consentir ou concluir o onboarding a query
    // é invalidada, e o guard precisa do estado novo, não do cache antigo.
    return await queryClient.ensureQueryData({
      ...getGetMeQueryOptions({ query: { retry: false, staleTime: 30_000 } }),
      revalidateIfStale: true,
    })
  } catch (error) {
    if (error instanceof ApiError && error.isUnauthenticated) return null
    throw error
  }
}

export async function requireSession(queryClient: QueryClient): Promise<MeOut> {
  const me = await loadMe(queryClient)
  if (!me) throw redirect({ to: '/entrar' })
  return me
}

/** Rotas do app: sessão + consentimento + onboarding completo. */
export async function requireReadyAccount(queryClient: QueryClient): Promise<MeOut> {
  const me = await requireSession(queryClient)
  if (me.consent_required) throw redirect({ to: '/onboarding' })
  if (!me.onboarding_complete) throw redirect({ to: '/onboarding/etapa' })
  return me
}

/** O painel não depende de onboarding: quem administra pode não usar o app. */
export async function requireAdmin(queryClient: QueryClient): Promise<MeOut> {
  const me = await requireSession(queryClient)
  if (me.role !== 'admin') throw redirect({ to: '/hoje' })
  return me
}

/** Quem já tem sessão não precisa ver login nem cadastro. */
export async function redirectIfSignedIn(queryClient: QueryClient): Promise<void> {
  const me = await loadMe(queryClient)
  if (!me) return
  if (me.consent_required) throw redirect({ to: '/onboarding' })
  if (!me.onboarding_complete) throw redirect({ to: '/onboarding/etapa' })
  throw redirect({ to: '/hoje' })
}
