import { cn } from '../lib/cn'

/** TODO(asset:logo.svg): placeholder de texto até a marca chegar em docs/refs/marca/. */
export function Logo({ className, negative = false }: { className?: string; negative?: boolean }) {
  return (
    <span
      className={cn(
        'font-title text-2xl font-extrabold tracking-tight',
        negative ? 'text-cream' : 'text-primary',
        className,
      )}
    >
      Órbita
    </span>
  )
}
