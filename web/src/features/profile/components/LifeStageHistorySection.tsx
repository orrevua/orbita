import { profileCopy } from '@/shared/copy'
import { formatDayMonth } from '@/shared/lib/dates'
import { lifeStageLabel } from '@/shared/lib/stages'
import { Card, CardTitle } from '@/shared/ui'
import { useLifeStageHistory } from '../hooks'

export function LifeStageHistorySection() {
  const { data } = useLifeStageHistory()
  const history = data?.history ?? []

  return (
    <Card className="flex flex-col gap-3">
      <CardTitle>{profileCopy.historyTitle}</CardTitle>
      {history.length === 0 ? (
        <p className="text-sm text-muted">{profileCopy.historyEmpty}</p>
      ) : (
        <ol className="flex flex-col gap-2">
          {history.map((item) => (
            <li key={`${item.life_stage}-${item.started_at}`} className="text-sm text-ink-2">
              <span className="font-bold text-ink">{lifeStageLabel(item.life_stage)}</span>
              {' · '}
              {formatDayMonth(item.started_at)}
              {item.ended_at ? ` até ${formatDayMonth(item.ended_at)}` : ' até hoje'}
            </li>
          ))}
        </ol>
      )}
    </Card>
  )
}
