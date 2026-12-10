import { Link, useRouterState } from '@tanstack/react-router'
import { BarChart3, CalendarDays, FileText, Home, User } from 'lucide-react'
import type { ReactNode } from 'react'
import { common } from '../copy'
import { cn } from '../lib/cn'

const items = [
  { to: '/hoje', label: common.nav.home, Icon: Home },
  { to: '/calendario', label: common.nav.calendar, Icon: CalendarDays },
  { to: '/insights', label: common.nav.insights, Icon: BarChart3 },
  { to: '/relatorios', label: common.nav.reports, Icon: FileText },
  { to: '/conta', label: common.nav.account, Icon: User },
] as const

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = useRouterState({ select: (state) => state.location.pathname })

  return (
    <div className="mx-auto flex min-h-dvh w-full max-w-app flex-col">
      <main className="flex-1 px-5 pb-28 pt-6">{children}</main>
      <nav
        aria-label="Navegação principal"
        className="fixed inset-x-0 bottom-0 mx-auto w-full max-w-app border-t border-line bg-card"
      >
        <ul className="flex">
          {items.map(({ to, label, Icon }) => {
            const active = pathname.startsWith(to)
            return (
              <li key={to} className="flex-1">
                <Link
                  to={to}
                  aria-current={active ? 'page' : undefined}
                  className={cn(
                    'flex min-h-[var(--tap-target)] flex-col items-center gap-1 py-2 text-xs',
                    active ? 'font-bold text-primary' : 'text-ink-2',
                  )}
                >
                  <Icon aria-hidden="true" className="h-5 w-5" />
                  {label}
                </Link>
              </li>
            )
          })}
        </ul>
      </nav>
    </div>
  )
}

export function PageHeader({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <header className="mb-4 flex flex-col gap-1">
      <h1 className="text-2xl text-ink">{title}</h1>
      {subtitle ? <p className="text-muted">{subtitle}</p> : null}
    </header>
  )
}
