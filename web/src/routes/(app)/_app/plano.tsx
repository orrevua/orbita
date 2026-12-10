import { createFileRoute } from '@tanstack/react-router'
import { PlanPanel } from '@/features/billing'
import { billingCopy, landingCopy } from '@/shared/copy'
import { Card, CardTitle, PageHeader } from '@/shared/ui'

function PlanRoute() {
  return (
    <>
      <PageHeader title={billingCopy.title} />
      <div className="flex flex-col gap-4">
        <PlanPanel />
        <Card>
          <CardTitle>{landingCopy.plans.plus.name}</CardTitle>
          <ul className="flex list-disc flex-col gap-1 pl-5 pt-2 text-sm text-ink-2">
            {landingCopy.plans.plus.items.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </Card>
        <p className="text-xs text-muted">{landingCopy.plans.note}</p>
      </div>
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/plano')({ component: PlanRoute })
