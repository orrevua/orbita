import { Link } from '@tanstack/react-router'
import type { ReportSummaryOut } from '@/shared/api/generated/model'
import { reportsCopy } from '@/shared/copy'
import { formatShort } from '@/shared/lib/dates'
import { Card, CardTitle } from '@/shared/ui'

export function ReportList({ reports }: { reports: ReportSummaryOut[] }) {
  return (
    <Card>
      <CardTitle>{reportsCopy.list}</CardTitle>
      {reports.length === 0 ? (
        <p className="pt-2 text-sm text-muted">{reportsCopy.empty}</p>
      ) : (
        <ul className="flex flex-col divide-y divide-line">
          {reports.map((report) => (
            <li key={report.id}>
              <Link
                to="/relatorios/$id"
                params={{ id: report.id }}
                className="flex min-h-[var(--tap-target)] flex-col py-3"
              >
                <span className="font-bold text-ink">
                  {reportsCopy.kindLabel[report.kind]} ·{' '}
                  {formatShort(report.period_start)} – {formatShort(report.period_end)}
                </span>
                <span className="text-sm text-muted">
                  {report.status === 'ready' ? reportsCopy.ready : reportsCopy.pendingPayment}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </Card>
  )
}
