import { useId } from 'react'
import { cn } from '../lib/cn'

type Props = {
  label: string
  /** Rótulo de cada ponto: a escala nunca é só número ou cor. */
  optionLabels: readonly string[]
  min: number
  value: number | null
  onChange: (value: number | null) => void
  clearLabel?: string
}

/**
 * Escala acessível (dor, energia, humor): radiogroup nativo, navegável por
 * teclado e anunciado com o texto de cada ponto, não só com a cor.
 */
export function Scale({ label, optionLabels, min, value, onChange, clearLabel }: Props) {
  const name = useId()
  return (
    <fieldset className="flex flex-col gap-2">
      <legend className="font-title text-base font-bold text-ink">{label}</legend>
      <div className="flex flex-wrap gap-2">
        {optionLabels.map((optionLabel, index) => {
          const optionValue = min + index
          const checked = value === optionValue
          return (
            <label
              key={optionValue}
              title={optionLabel}
              className={cn(
                'flex min-h-[var(--tap-target)] min-w-[var(--tap-target)] cursor-pointer',
                'flex-col items-center justify-center rounded-md border px-2 py-1 transition-colors',
                checked ? 'border-primary bg-primary text-white' : 'border-line bg-card text-ink-2',
              )}
            >
              <input
                type="radio"
                name={name}
                value={optionValue}
                checked={checked}
                onChange={() => onChange(optionValue)}
                className="sr-only"
              />
              <span aria-hidden="true" className="text-base font-bold">
                {optionValue}
              </span>
              <span className="sr-only">{`${optionValue} — ${optionLabel}`}</span>
            </label>
          )
        })}
      </div>
      <p aria-live="polite" className="min-h-5 text-sm text-muted">
        {value === null ? 'Sem registro' : optionLabels[value - min]}
      </p>
      {clearLabel && value !== null ? (
        <button
          type="button"
          onClick={() => onChange(null)}
          className="self-start text-sm font-medium text-primary underline"
        >
          {clearLabel}
        </button>
      ) : null}
    </fieldset>
  )
}
