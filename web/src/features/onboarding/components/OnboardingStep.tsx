import type { ReactNode } from 'react'
import { Logo } from '@/shared/ui'

/** Cabeçalho comum dos passos, com o progresso ("2 de 4") do protótipo. */
export function OnboardingStep({
  step,
  totalSteps,
  title,
  hint,
  children,
}: {
  step: number
  totalSteps: number
  title: string
  hint?: string
  children: ReactNode
}) {
  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-app flex-col gap-5 px-5 py-8">
      <div className="flex items-center justify-between">
        <Logo className="text-xl" />
        <p className="text-sm text-muted">{`${String(step).padStart(2, '0')} de ${String(
          totalSteps,
        ).padStart(2, '0')}`}</p>
      </div>
      <div
        className="h-1 w-full overflow-hidden rounded-pill bg-line"
        role="progressbar"
        aria-valuenow={step}
        aria-valuemin={1}
        aria-valuemax={totalSteps}
        aria-label={`Passo ${step} de ${totalSteps}`}
      >
        <div className="h-full bg-primary" style={{ width: `${(step / totalSteps) * 100}%` }} />
      </div>
      <header className="flex flex-col gap-1">
        <h1 className="text-2xl text-ink">{title}</h1>
        {hint ? <p className="text-muted">{hint}</p> : null}
      </header>
      {children}
    </main>
  )
}
