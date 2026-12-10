import { createFileRoute } from '@tanstack/react-router'
import { MetricsPanel, ResearchExport } from '@/features/admin'
import { adminCopy } from '@/shared/copy'
import { requireAdmin } from '@/shared/lib/guards'
import { PageHeader } from '@/shared/ui'

function AdminRoute() {
  return (
    <main className="mx-auto w-full max-w-3xl px-5 py-8">
      <PageHeader title={adminCopy.title} subtitle={adminCopy.subtitle} />
      <div className="flex flex-col gap-4">
        <MetricsPanel />
        <ResearchExport />
      </div>
    </main>
  )
}

export const Route = createFileRoute('/(admin)/admin')({
  beforeLoad: ({ context }) => requireAdmin(context.queryClient),
  component: AdminRoute,
})
