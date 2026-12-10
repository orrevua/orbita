import { calendarCopy } from '@/shared/copy'

export function CalendarLegend({ showsFertility }: { showsFertility: boolean }) {
  const items = [
    { label: calendarCopy.legend.period, className: 'bg-primary' },
    { label: calendarCopy.legend.prediction, className: 'border border-dashed border-primary' },
    { label: calendarCopy.legend.logged, className: 'bg-green' },
    ...(showsFertility ? [{ label: calendarCopy.legend.fertile, className: 'bg-lilac-bg' }] : []),
  ]

  return (
    <ul className="flex flex-wrap gap-3 pt-3 text-xs text-ink-2">
      {items.map((item) => (
        <li key={item.label} className="flex items-center gap-1.5">
          <span aria-hidden="true" className={`h-3 w-3 rounded-full ${item.className}`} />
          {item.label}
        </li>
      ))}
    </ul>
  )
}
