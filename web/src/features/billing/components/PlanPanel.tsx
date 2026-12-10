import { billingCopy, common } from '@/shared/copy'
import { formatLong } from '@/shared/lib/dates'
import { Button, Card, CardTitle, Loading } from '@/shared/ui'
import { useCancelSubscriptionMutation, useEntitlements, useSubscribe, useSubscription } from '../hooks'

export function PlanPanel() {
  const entitlements = useEntitlements()
  const subscription = useSubscription()
  const subscribe = useSubscribe()
  const cancel = useCancelSubscriptionMutation()

  if (entitlements.isPending || !entitlements.data) return <Loading />
  const isPlus = entitlements.data.plan === 'plus'
  const periodEnd = subscription.data?.current_period_end

  return (
    <Card className="flex flex-col gap-3">
      <CardTitle>{isPlus ? billingCopy.plus : billingCopy.free}</CardTitle>
      <p className="text-sm text-ink-2">{isPlus ? billingCopy.plusBody : billingCopy.freeBody}</p>

      {isPlus && periodEnd ? (
        <p className="text-sm text-muted">
          {billingCopy.activeUntil} {formatLong(periodEnd.slice(0, 10))}
        </p>
      ) : null}
      {subscription.data?.status === 'canceled' ? (
        <p className="text-sm text-muted">{billingCopy.canceled}</p>
      ) : null}

      {isPlus ? (
        <Button
          variant="danger"
          disabled={cancel.isPending || subscription.data?.status === 'canceled'}
          onClick={() => cancel.mutate()}
        >
          {cancel.isPending ? common.saving : billingCopy.cancel}
        </Button>
      ) : (
        <>
          <Button disabled={subscribe.isPending} onClick={() => subscribe.mutate()}>
            {subscribe.isPending ? common.loading : billingCopy.subscribe}
          </Button>
          <p className="text-xs text-muted">{billingCopy.goToCheckout}</p>
        </>
      )}
      <p className="text-xs text-muted">{billingCopy.noCardStored}</p>
    </Card>
  )
}
