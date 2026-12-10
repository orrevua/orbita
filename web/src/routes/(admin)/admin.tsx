import { createFileRoute } from '@tanstack/react-router'
import { requireAdmin } from '@/shared/lib/guards'
import { PageHeader } from '@/shared/ui'

function AdminRoute() {
  return (
    <main className="mx-auto w-full max-w-3xl px-5 py-8">
      <PageHeader title="Painel" subtitle="Métricas agregadas. Em construção na fase 4." />
    </main>
  )
}

export const Route = createFileRoute('/(admin)/admin')({
  beforeLoad: ({ context }) => requireAdmin(context.queryClient),
  component: AdminRoute,
})
