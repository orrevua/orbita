import type { ReactNode } from 'react'
import { cn } from '../lib/cn'

export type ChoiceOption<T extends string> = {
  value: T
  label: string
  description?: string
  icon?: ReactNode
}

type Props<T extends string> = {
  legend: string
  hint?: string
  options: readonly ChoiceOption<T>[]
  value: T | null
  onChange: (value: T) => void
  name: string
  /** Esconde a legenda visualmente quando o título da tela já diz a mesma coisa. */
  legendHidden?: boolean
}

// Com muitas opções curtas a coluna única fica longa demais em tela larga.
const MANY_OPTIONS = 6

/** Lista de escolha única (radiogroup nativo: teclado e leitor de tela funcionam). */
export function ChoiceList<T extends string>({
  legend,
  hint,
  options,
  value,
  onChange,
  name,
  legendHidden = false,
}: Props<T>) {
  const dense = options.length >= MANY_OPTIONS && options.every((o) => !o.description)
  return (
    <fieldset className={cn('flex flex-col gap-3', dense && 'sm:grid sm:grid-cols-2')}>
      <legend
        className={cn(
          legendHidden ? 'sr-only' : 'mb-1 font-title text-lg font-bold text-ink',
          dense && !legendHidden && 'sm:col-span-2',
        )}
      >
        {legend}
      </legend>
      {hint && !legendHidden ? (
        <p className={cn('-mt-1 mb-1 text-sm text-muted', dense && 'sm:col-span-2')}>{hint}</p>
      ) : null}
      {options.map((option) => (
        <label
          key={option.value}
          className={cn(
            'flex min-h-[var(--tap-target)] cursor-pointer items-center justify-between gap-3',
            'rounded-lg border bg-card p-4 transition-colors',
            value === option.value ? 'border-primary bg-primary-soft' : 'border-line',
          )}
        >
          <span className="flex items-center gap-3">
            {option.icon}
            <span className="flex flex-col">
              <span className="font-bold text-ink">{option.label}</span>
              {option.description ? (
                <span className="text-sm text-muted">{option.description}</span>
              ) : null}
            </span>
          </span>
          <input
            type="radio"
            name={name}
            value={option.value}
            checked={value === option.value}
            onChange={() => onChange(option.value)}
            className="h-5 w-5 shrink-0 accent-[var(--red)]"
          />
        </label>
      ))}
    </fieldset>
  )
}

type MultiProps<T extends string> = {
  legend: string
  hint?: string
  options: readonly ChoiceOption<T>[]
  values: readonly T[]
  onToggle: (value: T) => void
  legendHidden?: boolean
}

/** Escolha múltipla em chips. Continua sendo checkbox: nunca só cor ou ícone. */
export function ChipGroup<T extends string>({
  legend,
  hint,
  options,
  values,
  onToggle,
  legendHidden = false,
}: MultiProps<T>) {
  return (
    <fieldset className="flex flex-col gap-2">
      <legend className={legendHidden ? 'sr-only' : 'font-title text-base font-bold text-ink'}>
        {legend}
      </legend>
      {hint && !legendHidden ? <p className="text-sm text-muted">{hint}</p> : null}
      <div className="flex flex-wrap gap-2 pt-1">
        {options.map((option) => {
          const checked = values.includes(option.value)
          return (
            <label
              key={option.value}
              className={cn(
                'flex min-h-[var(--tap-target)] cursor-pointer items-center gap-2 rounded-pill',
                'border px-4 py-2 text-sm transition-colors',
                checked
                  ? 'border-primary bg-primary-soft font-bold text-ink'
                  : 'border-line bg-card text-ink-2',
              )}
            >
              <input
                type="checkbox"
                checked={checked}
                onChange={() => onToggle(option.value)}
                className="h-4 w-4 accent-[var(--red)]"
              />
              {option.label}
            </label>
          )
        })}
      </div>
    </fieldset>
  )
}
