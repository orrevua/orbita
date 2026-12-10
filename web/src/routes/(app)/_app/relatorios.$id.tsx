import { createFileRoute, Link } from '@tanstack/react-router'
import { useState } from 'react'
import { useBuyReport } from '@/features/billing'
import { isPaymentRequired, ReportContent, useReport, usePdfDownload } from '@/features/reports'
import { common, reportsCopy } from '@/shared/copy'
import { Button, Card, CardTitle, ErrorMessage, Loading, PageHeader } from '@/shared/ui'

function ReportRoute() {
  const { id } = Route.useParams()
  const [includeNotes] = useState(false)
  const { data, isPending, error } = useReport(id, includeNotes)
  const buy = useBuyReport()
  const pdf = usePdfDownload(id)

  if (isPending) return <Loading />

  if (error && isPaymentRequired(error)) {
    return (
      <Card className="flex flex-col gap-3">
        <CardTitle>{reportsCopy.locked.title}</CardTitle>
        <p className="text-sm text-ink-2">{reportsCopy.locked.body}</p>
        <Link to="/plano">
          <Button size="full">{reportsCopy.locked.subscribe}</Button>
        </Link>
        <Button
          variant="secondary"
          size="full"
          disabled={buy.isPending}
          onClick={() => buy.mutate({ data: { report_id: id } })}
        >
          {buy.isPending ? common.loading : reportsCopy.locked.buyOne}
        </Button>
      </Card>
    )
  }

  if (error || !data) return <ErrorMessage>{common.genericError}</ErrorMessage>

  return (
    <>
      <PageHeader title={reportsCopy.title} subtitle={reportsCopy.kindLabel[data.kind]} />
      <div className="flex flex-col gap-4">
        <ReportContent content={data} />
        <Button
          size="full"
          disabled={pdf.pending}
          onClick={() => void pdf.download(includeNotes)}
        >
          {pdf.pending ? common.loading : reportsCopy.downloadPdf}
        </Button>
        {pdf.error ? <ErrorMessage>{pdf.error}</ErrorMessage> : null}
      </div>
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/relatorios/$id')({ component: ReportRoute })
