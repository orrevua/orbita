import { useId } from 'react'
import { cn } from '../lib/cn'

type Props = {
  label: string
  description?: string
  checked: boolean
  onChange: (checked: boolean) => void
  disabled?: boolean
}

/** Switch acessível: é um checkbox real, operável por teclado e leitor de tela. */
export function Toggle({ label, description, checked, onChange, disabled }: Props) {
  const id = useId()
  return (
    <div className="flex items-center justify-between gap-4 py-2">
      <div className="flex flex-col">
        <label htmlFor={id} className="font-medium text-ink">
          {label}
        </label>
        {description ? <span className="text-sm text-muted">{description}</span> : null}
      </div>
      <input
        id={id}
        type="checkbox"
        role="switch"
        checked={checked}
        disabled={disabled}
        onChange={(event) => onChange(event.target.checked)}
        className={cn(
          'relative h-7 w-12 shrink-0 cursor-pointer appearance-none rounded-pill transition-colors',
          'before:absolute before:left-1 before:top-1 before:h-5 before:w-5 before:rounded-full',
          'before:bg-white before:transition-transform checked:before:translate-x-5',
          checked ? 'bg-primary' : 'bg-[var(--toggle-off)]',
          disabled && 'opacity-50',
        )}
      />
    </div>
  )
}
