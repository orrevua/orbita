import { createFileRoute, Outlet } from '@tanstack/react-router'
import { requireSession } from '@/shared/lib/guards'

/** Layout do onboarding: só exige sessão; cada passo cuida do seu conteúdo. */
export const Route = createFileRoute('/(onboarding)/onboarding')({
  beforeLoad: ({ context }) => requireSession(context.queryClient),
  component: () => <Outlet />,
})
