// ref: protótipo, tela "Registros"
import type { CalendarDayOut } from '@/shared/api/generated/model'
import { calendarCopy } from '@/shared/copy'
import { cn } from '@/shared/lib/cn'
import { formatWeekdayLong } from '@/shared/lib/dates'

/** Grade do mês. Estado nunca é só cor: cada dia tem rótulo no `aria-label`. */
export function MonthGrid({
  days,
  showsFertility,
  onSelect,
}: {
  days: CalendarDayOut[]
  showsFertility: boolean
  onSelect: (date: string) => void
}) {
  const first = days[0]
  const leading = first ? new Date(`${first.date}T00:00:00`).getDay() : 0

  return (
    <div>
      <div className="grid grid-cols-7 gap-1 pb-2">
        {calendarCopy.weekdays.map((weekday, index) => (
          <abbr
            key={index}
            title={calendarCopy.weekdaysLong[index]}
            className="text-center text-xs font-medium text-muted no-underline"
          >
            {weekday}
          </abbr>
        ))}
      </div>
      <div className="grid grid-cols-7 gap-1">
        {Array.from({ length: leading }, (_, index) => (
          <span key={`empty-${index}`} />
        ))}
        {days.map((day) => (
          <button
            key={day.date}
            type="button"
            onClick={() => onSelect(day.date)}
            aria-label={describe(day, showsFertility)}
            className={cn(
              'flex min-h-[var(--tap-target)] flex-col items-center justify-center rounded-md',
              'border text-sm transition-colors',
              day.in_period
                ? 'border-primary bg-primary font-bold text-white'
                : day.predicted_period
                  ? 'border-primary border-dashed text-primary'
                  : 'border-transparent text-ink-2 hover:bg-primary-soft',
              showsFertility && day.fertile && !day.in_period ? 'bg-lilac-bg' : '',
            )}
          >
            <span>{Number(day.date.slice(8, 10))}</span>
            <span
              aria-hidden="true"
              className={cn(
                'mt-0.5 h-1 w-1 rounded-full',
                day.has_log ? 'bg-green' : 'bg-transparent',
              )}
            />
          </button>
        ))}
      </div>
    </div>
  )
}

function describe(day: CalendarDayOut, showsFertility: boolean): string {
  const parts = [formatWeekdayLong(day.date)]
  if (day.in_period) parts.push(calendarCopy.legend.period)
  if (day.predicted_period) parts.push(calendarCopy.legend.prediction)
  if (showsFertility && day.fertile) parts.push(calendarCopy.legend.fertile)
  if (day.has_log) parts.push(calendarCopy.legend.logged)
  if (day.pain_level !== null) parts.push(calendarCopy.painOf(day.pain_level))
  return parts.join(', ')
}
