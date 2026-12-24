import { Link, useRouterState } from '@tanstack/react-router'
import { BarChart3, CalendarDays, FileText, Home, User } from 'lucide-react'
import type { ReactNode } from 'react'
import { common } from '../copy'
import { cn } from '../lib/cn'
import { Logo } from './logo'

const items = [
  { to: '/hoje', label: common.nav.home, Icon: Home },
  { to: '/calendario', label: common.nav.calendar, Icon: CalendarDays },
  { to: '/insights', label: common.nav.insights, Icon: BarChart3 },
  { to: '/relatorios', label: common.nav.reports, Icon: FileText },
  { to: '/conta', label: common.nav.account, Icon: User },
] as const

function useActivePath() {
  return useRouterState({ select: (state) => state.location.pathname })
}

/** Até `md` a navegação fica embaixo, ao alcance do polegar. */
function BottomNav({ pathname }: { pathname: string }) {
  return (
    <nav
      aria-label={common.nav.label}
      className="fixed inset-x-0 bottom-0 border-t border-line bg-card md:hidden"
    >
      <ul className="mx-auto flex w-full max-w-app">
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
  )
}

/** De `md` para cima vira coluna lateral fixa: a tela larga não fica vazia. */
function SideNav({ pathname }: { pathname: string }) {
  return (
    // A lateral estica com a página (`items-stretch` do flex); só o miolo gruda.
    <aside className="hidden w-56 shrink-0 border-r border-line bg-card md:block lg:w-64">
      <div className="sticky top-0 flex flex-col gap-6 px-4 py-6">
        <Link to="/hoje" className="px-2">
          <Logo />
        </Link>
        <nav aria-label={common.nav.label}>
          <ul className="flex flex-col gap-1">
            {items.map(({ to, label, Icon }) => {
              const active = pathname.startsWith(to)
              return (
                <li key={to}>
                  <Link
                    to={to}
                    aria-current={active ? 'page' : undefined}
                    className={cn(
                      'flex min-h-[var(--tap-target)] items-center gap-3 rounded-pill px-4 text-sm',
                      active
                        ? 'bg-primary-soft font-bold text-primary'
                        : 'text-ink-2 hover:bg-primary-soft',
                    )}
                  >
                    <Icon aria-hidden="true" className="h-5 w-5 shrink-0" />
                    {label}
                  </Link>
                </li>
              )
            })}
          </ul>
        </nav>
      </div>
    </aside>
  )
}

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = useActivePath()

  return (
    <div className="min-h-dvh md:flex">
      <SideNav pathname={pathname} />
      <div className="min-w-0 flex-1">
        <main className="mx-auto w-full max-w-app px-5 pb-28 pt-6 md:max-w-3xl md:pb-12 lg:max-w-5xl lg:px-8">
          {children}
        </main>
      </div>
      <BottomNav pathname={pathname} />
    </div>
  )
}

export function PageHeader({
  title,
  subtitle,
  art,
}: {
  title: string
  subtitle?: string
  /** Ilustração decorativa ao lado do título; some no celular, onde o espaço é do conteúdo. */
  art?: ReactNode
}) {
  return (
    <header className="mb-4 flex items-center justify-between gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="text-2xl text-ink lg:text-3xl">{title}</h1>
        {subtitle ? <p className="text-muted">{subtitle}</p> : null}
      </div>
      {art ? <div className="hidden shrink-0 sm:block">{art}</div> : null}
    </header>
  )
}

/**
 * Duas colunas a partir de `lg`, uma só no celular.
 * `items-start` para um card curto não esticar à altura do vizinho.
 */
export function PageColumns({ children }: { children: ReactNode }) {
  return <div className="flex flex-col gap-4 lg:grid lg:grid-cols-2 lg:items-start">{children}</div>
}

/** Agrupa cards que devem ficar juntos dentro de uma coluna. */
export function Column({ children }: { children: ReactNode }) {
  return <div className="flex flex-col gap-4">{children}</div>
}
