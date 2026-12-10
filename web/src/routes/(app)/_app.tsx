import { createFileRoute, Outlet } from '@tanstack/react-router'
import { AppShell } from '@/shared/ui'
import { requireReadyAccount } from '@/shared/lib/guards'

/** Grupo do app logado: sessão + consentimento + onboarding completo. */
export const Route = createFileRoute('/(app)/_app')({
  beforeLoad: ({ context }) => requireReadyAccount(context.queryClient),
  component: () => (
    <AppShell>
      <Outlet />
    </AppShell>
  ),
})
