import { createFileRoute } from '@tanstack/react-router'
import { PageHeader } from '@/shared/ui'

function Page() {
  return <PageHeader title="Insights" subtitle="Em construção." />
}

export const Route = createFileRoute('/(app)/_app/insights')({ component: Page })
