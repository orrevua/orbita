import type { ReactNode } from 'react'
import { Link } from '@tanstack/react-router'
import { Logo } from '@/shared/ui'

export function AuthLayout({
  title,
  subtitle,
  children,
  footer,
}: {
  title: string
  subtitle: string
  children: ReactNode
  footer: ReactNode
}) {
  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-app flex-col gap-6 px-5 py-10">
      <Link to="/" className="self-start">
        <Logo />
      </Link>
      <header className="flex flex-col gap-1">
        <h1 className="text-2xl text-ink">{title}</h1>
        <p className="text-muted">{subtitle}</p>
      </header>
      {children}
      <div className="text-center text-sm">{footer}</div>
    </main>
  )
}
