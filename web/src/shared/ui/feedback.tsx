import type { ReactNode } from 'react'
import { cn } from '../lib/cn'
import { legal } from '../copy/legal'

/** Aviso médico obrigatório em toda tela de previsão e no relatório. */
export function MedicalDisclaimer({ className }: { className?: string }) {
  return (
    <p className={cn('rounded-md bg-olive-bg p-3 text-sm text-ink-2', className)}>
      {legal.medicalDisclaimer}
    </p>
  )
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string
  description: string
  action?: ReactNode
}) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-lg border border-line bg-card p-8 text-center">
      <h3 className="font-title text-lg font-bold text-ink">{title}</h3>
      <p className="text-sm text-muted">{description}</p>
      {action}
    </div>
  )
}

export function ErrorMessage({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="rounded-md bg-primary-soft p-3 text-sm font-medium text-ink">
      {children}
    </p>
  )
}

export function Loading({ label = 'Carregando…' }: { label?: string }) {
  return (
    <p role="status" className="p-6 text-center text-sm text-muted">
      {label}
    </p>
  )
}

/** Caixa de atenção sem tom alarmista: sempre sugere conversar com profissional. */
export function GentleNotice({ children }: { children: ReactNode }) {
  return (
    <div className="rounded-lg border border-line bg-peach p-4 text-sm text-ink">{children}</div>
  )
}
