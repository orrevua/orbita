import { createFileRoute } from '@tanstack/react-router'
import { PageHeader } from '@/shared/ui'

function Page() {
  return <PageHeader title="Plano" subtitle="Em construção." />
}

export const Route = createFileRoute('/(app)/_app/plano')({ component: Page })
