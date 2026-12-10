import { createFileRoute, Link } from '@tanstack/react-router'
import { Paywall } from '@/features/billing'
import { InsightsPanel, useInsights } from '@/features/insights'
import { insightsCopy } from '@/shared/copy'
import { Button, ErrorMessage, Loading, PageHeader } from '@/shared/ui'

function InsightsRoute() {
  const { data, isPending, isError } = useInsights()

  return (
    <>
      <PageHeader title={insightsCopy.title} subtitle={insightsCopy.subtitle} />
      {isPending ? <Loading /> : null}
      {isError ? <ErrorMessage>Não conseguimos carregar seus insights agora.</ErrorMessage> : null}
      {data ? (
        <div className="flex flex-col gap-4">
          <InsightsPanel insights={data} />
          {data.advanced_available ? null : (
            <Paywall
              feature="advanced_insights"
              title={insightsCopy.advanced.title}
              description={insightsCopy.advanced.locked}
              action={
                <Link to="/plano">
                  <Button size="full">{insightsCopy.advanced.cta}</Button>
                </Link>
              }
            >
              <span />
            </Paywall>
          )}
        </div>
      ) : null}
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/insights')({ component: InsightsRoute })
