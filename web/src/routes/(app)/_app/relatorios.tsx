import { createFileRoute } from '@tanstack/react-router'
import { PageHeader } from '@/shared/ui'

function Page() {
  return <PageHeader title="Relatórios" subtitle="Em construção." />
}

export const Route = createFileRoute('/(app)/_app/relatorios')({ component: Page })
