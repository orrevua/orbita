// ref: protótipo, tela "Seu histórico"
import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { NewReportForm, ReportList, useReports } from '@/features/reports'
import { reportsCopy } from '@/shared/copy'
import { Loading, PageHeader } from '@/shared/ui'

function ReportsRoute() {
  const navigate = useNavigate()
  const reports = useReports()

  return (
    <>
      <PageHeader title={reportsCopy.title} subtitle={reportsCopy.subtitle} />
      <div className="flex flex-col gap-4 lg:grid lg:auto-rows-min lg:grid-cols-2 lg:items-start">
        <NewReportForm
          onCreated={(report) =>
            void navigate({ to: '/relatorios/$id', params: { id: report.id } })
          }
        />
        {reports.isPending ? <Loading /> : <ReportList reports={reports.data ?? []} />}
      </div>
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/relatorios/')({ component: ReportsRoute })
