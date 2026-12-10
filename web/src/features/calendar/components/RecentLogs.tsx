import type { DailyLogSummary } from '@/shared/api/generated/model'
import { calendarCopy, dailyLogCopy } from '@/shared/copy'
import { formatWeekdayLong } from '@/shared/lib/dates'

/** Lista de registros do mês, do mais recente para o mais antigo. */
export function RecentLogs({
  logs,
  onSelect,
}: {
  logs: DailyLogSummary[]
  onSelect: (date: string) => void
}) {
  if (logs.length === 0) return <p className="text-sm text-muted">{calendarCopy.empty}</p>

  return (
    <ul className="flex flex-col divide-y divide-line">
      {[...logs].reverse().map((log) => (
        <li key={log.date}>
          <button
            type="button"
            onClick={() => onSelect(log.date)}
            className="flex min-h-[var(--tap-target)] w-full flex-col items-start py-3 text-left"
          >
            <span className="font-bold text-ink">{formatWeekdayLong(log.date)}</span>
            <span className="text-sm text-muted">{summarize(log)}</span>
          </button>
        </li>
      ))}
    </ul>
  )
}

function summarize(log: DailyLogSummary): string {
  const bleeding = log.bleeding
    ? dailyLogCopy.bleeding.options[log.bleeding as keyof typeof dailyLogCopy.bleeding.options]
    : calendarCopy.noFlow
  const pain = log.pain_level === null ? calendarCopy.noPain : calendarCopy.painOf(log.pain_level)
  const energy =
    log.energy === null
      ? null
      : calendarCopy.energyLabel(dailyLogCopy.energy.levels[log.energy - 1] ?? '')
  return [bleeding, energy, pain].filter(Boolean).join(' · ')
}
