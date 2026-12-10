import { todayCopy } from '@/shared/copy'

const DOTS = 28
const RADIUS = 76
const CENTER = 90

/** Anel do dia do ciclo. Decorativo: o número e a fase também vão em texto. */
export function CycleRing({
  cycleDay,
  cycleLength,
  phaseLabel,
}: {
  cycleDay: number
  cycleLength: number
  phaseLabel: string
}) {
  const progress = Math.min(1, cycleDay / Math.max(cycleLength, 1))

  return (
    <div className="flex flex-col items-center gap-2">
      <svg width={180} height={180} viewBox="0 0 180 180" aria-hidden="true">
        {Array.from({ length: DOTS }, (_, index) => {
          const angle = (index / DOTS) * 2 * Math.PI - Math.PI / 2
          const filled = index / DOTS <= progress
          return (
            <circle
              key={index}
              cx={CENTER + RADIUS * Math.cos(angle)}
              cy={CENTER + RADIUS * Math.sin(angle)}
              r={filled ? 4 : 3}
              fill={filled ? 'var(--red)' : 'var(--line)'}
            />
          )
        })}
        <circle cx={CENTER} cy={CENTER} r={56} fill="var(--red-tint)" />
      </svg>
      <div className="-mt-28 flex flex-col items-center pb-16">
        <p className="text-xs uppercase tracking-wide text-muted">{todayCopy.cycleDay}</p>
        <p className="font-title text-4xl font-extrabold text-primary">{cycleDay}</p>
      </div>
      <p className="font-bold text-ink">{phaseLabel}</p>
    </div>
  )
}
