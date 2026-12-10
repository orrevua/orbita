import { createRootRouteWithContext, Outlet } from '@tanstack/react-router'
import type { QueryClient } from '@tanstack/react-query'

export type RouterContext = { queryClient: QueryClient }

export const Route = createRootRouteWithContext<RouterContext>()({
  component: () => <Outlet />,
  notFoundComponent: () => (
    <main className="mx-auto flex min-h-dvh max-w-app flex-col items-center justify-center gap-3 px-5 text-center">
      <h1 className="text-2xl text-ink">Essa página não existe</h1>
      <a href="/" className="font-medium text-primary underline">
        Voltar para o início
      </a>
    </main>
  ),
})
