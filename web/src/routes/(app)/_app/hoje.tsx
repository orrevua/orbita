// ref: protótipo, tela "Início"
import { createFileRoute } from '@tanstack/react-router'
import { PageHeader } from '@/shared/ui'

function TodayRoute() {
  return <PageHeader title="Hoje" subtitle="Em construção na fase 2." />
}

export const Route = createFileRoute('/(app)/_app/hoje')({ component: TodayRoute })
