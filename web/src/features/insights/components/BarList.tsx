/** Lista com barra proporcional. O número vai sempre em texto, não só na barra. */
export function BarList({
  title,
  items,
}: {
  title: string
  items: { label: string; value: number; note?: string }[]
}) {
  const max = Math.max(...items.map((item) => item.value), 1)

  return (
    <section className="flex flex-col gap-2">
      <h3 className="font-bold text-ink">{title}</h3>
      <ul className="flex flex-col gap-2">
        {items.map((item) => (
          <li key={item.label} className="flex flex-col gap-1">
            <div className="flex items-baseline justify-between gap-3 text-sm">
              <span className="text-ink">{item.label}</span>
              <span className="text-muted">{item.note ?? item.value}</span>
            </div>
            <div className="h-2 w-full rounded-pill bg-line" aria-hidden="true">
              <div
                className="h-2 rounded-pill bg-primary"
                style={{ width: `${(item.value / max) * 100}%` }}
              />
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}
