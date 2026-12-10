import { createFileRoute, Outlet } from '@tanstack/react-router'

/** Layout do grupo de relatórios: a lista e cada relatório entram aqui. */
export const Route = createFileRoute('/(app)/_app/relatorios')({
  component: () => <Outlet />,
})
