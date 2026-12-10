import type { ReactNode } from 'react'
import { Card, CardTitle, GentleNotice } from '@/shared/ui'
import { useEntitlements } from '../hooks'

/**
 * Componente de paywall: pergunta a `/me/entitlements`, nunca ao plano "na mão".
 * `fallback` é o que aparece quando o recurso não está liberado.
 */
export function Paywall({
  feature,
  title,
  description,
  action,
  children,
}: {
  feature: 'advanced_insights'
  title: string
  description: string
  action?: ReactNode
  children: ReactNode
}) {
  const { data } = useEntitlements()
  if (data?.[feature]) return <>{children}</>

  return (
    <Card className="flex flex-col gap-3">
      <CardTitle>{title}</CardTitle>
      <GentleNotice>{description}</GentleNotice>
      {action}
    </Card>
  )
}
