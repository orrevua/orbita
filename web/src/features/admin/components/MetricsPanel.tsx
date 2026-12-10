import type { MetricsOut } from '@/shared/api/generated/model'
import { useGetAdminMetrics } from '@/shared/api/generated/admin/admin'
import { adminCopy } from '@/shared/copy'
import {
  contraceptionLabel,
  lifeStageLabel,
  type Contraception,
  type LifeStage,
} from '@/shared/lib/stages'
import { Card, CardTitle, ErrorMessage, Loading } from '@/shared/ui'

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-baseline justify-between gap-4 py-1.5">
      <span className="text-sm text-muted">{label}</span>
      <span className="font-title text-lg font-bold">{value}</span>
    </div>
  )
}

function percent(value: number | null | undefined) {
  return value === null || value === undefined ? adminCopy.empty : `${value}%`
}

type DistributionProps = {
  title: string
  counts: Record<string, number>
  label: (key: string) => string
}

function Distribution({ title, counts, label }: DistributionProps) {
  const entries = Object.entries(counts)
  return (
    <Card>
      <CardTitle>{title}</CardTitle>
      {entries.length === 0 ? (
        <p className="text-sm text-muted">{adminCopy.empty}</p>
      ) : (
        entries.map(([key, count]) => (
          <Stat key={key} label={label(key)} value={String(count)} />
        ))
      )}
      <p className="mt-2 text-xs text-muted">{adminCopy.suppressed}</p>
    </Card>
  )
}

export function MetricsPanel() {
  const { data, isPending, isError } = useGetAdminMetrics()

  if (isPending) return <Loading />
  if (isError || !data) return <ErrorMessage>{adminCopy.empty}</ErrorMessage>
  const metrics: MetricsOut = data

  return (
    <div className="flex flex-col gap-4">
      <Card>
        <Stat label={adminCopy.usersTotal} value={String(metrics.users_total)} />
      </Card>

      <Card>
        <CardTitle>{adminCopy.retention}</CardTitle>
        {metrics.retention.map((window) => (
          <Stat
            key={window.window_days}
            label={adminCopy.retentionWindow(window.window_days)}
            value={percent(window.percent_active)}
          />
        ))}
      </Card>

      <Card>
        <Stat label={adminCopy.stageChangers} value={String(metrics.stage_changers_total)} />
        <Stat
          label={adminCopy.stageChangersActive}
          value={percent(metrics.stage_changers_still_active_percent)}
        />
        <Stat label={adminCopy.withoutFertility} value={String(metrics.without_fertility_total)} />
        <Stat
          label={adminCopy.withoutFertilityActive}
          value={percent(metrics.without_fertility_active_percent)}
        />
      </Card>

      <Card>
        <CardTitle>{adminCopy.reportsByKind}</CardTitle>
        {Object.entries(metrics.reports_by_kind).map(([kind, count]) => (
          <Stat key={kind} label={adminCopy.reportKinds[kind] ?? kind} value={String(count)} />
        ))}
        <CardTitle className="mt-3">{adminCopy.reportsByAccess}</CardTitle>
        {Object.entries(metrics.reports_by_access).map(([access, count]) => (
          <Stat
            key={access}
            label={adminCopy.reportAccess[access] ?? access}
            value={String(count)}
          />
        ))}
      </Card>

      <Card>
        <Stat
          label={adminCopy.conversionSubscription}
          value={percent(metrics.subscription_conversion_percent)}
        />
        <Stat
          label={adminCopy.conversionOneOff}
          value={percent(metrics.one_off_conversion_percent)}
        />
      </Card>

      <Distribution
        title={adminCopy.byLifeStage}
        counts={metrics.by_life_stage}
        label={(key) =>
          key === 'nao_informado' ? adminCopy.notInformed : lifeStageLabel(key as LifeStage)
        }
      />
      <Distribution
        title={adminCopy.byContraception}
        counts={metrics.by_contraception}
        label={(key) => contraceptionLabel(key as Contraception)}
      />
    </div>
  )
}
