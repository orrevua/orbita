import { formatShort } from '@/shared/lib/dates'

const WIDTH = 320
const HEIGHT = 110
const MAX_PAIN = 10

/** Curva de dor. Decorativa: os mesmos dados vão em tabela para leitor de tela. */
export function PainCurve({ points }: { points: { date: string; level: number }[] }) {
  if (points.length === 0) return null

  const step = points.length > 1 ? WIDTH / (points.length - 1) : 0
  const path = points
    .map((point, index) => {
      const x = index * step
      const y = HEIGHT - (point.level / MAX_PAIN) * HEIGHT
      return `${index === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`
    })
    .join(' ')

  return (
    <div>
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        className="h-28 w-full"
        role="img"
        aria-label={`Dor de ${formatShort(points[0]!.date)} a ${formatShort(points[points.length - 1]!.date)}`}
      >
        <path d={path} fill="none" stroke="var(--red)" strokeWidth={2} />
        {points.map((point, index) => (
          <circle
            key={point.date}
            cx={index * step}
            cy={HEIGHT - (point.level / MAX_PAIN) * HEIGHT}
            r={3}
            fill="var(--red)"
          />
        ))}
      </svg>
      <table className="sr-only">
        <caption>Dor por dia</caption>
        <tbody>
          {points.map((point) => (
            <tr key={point.date}>
              <th scope="row">{formatShort(point.date)}</th>
              <td>{point.level}/10</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
