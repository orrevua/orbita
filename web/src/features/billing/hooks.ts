import { useQueryClient } from '@tanstack/react-query'
import {
  getGetEntitlementsQueryKey,
  getGetSubscriptionQueryKey,
  useCancelSubscription,
  useGetEntitlements,
  useGetSubscription,
  useStartOneOffReportCheckout,
  useStartSubscriptionCheckout,
} from '@/shared/api/generated/billing/billing'

/** Acesso pago vem sempre daqui: nunca checar plano "na mão" na tela. */
export function useEntitlements() {
  return useGetEntitlements({ query: { staleTime: 60_000 } })
}

export function useSubscription() {
  return useGetSubscription()
}

function goToCheckout(checkout: { checkout_url: string }) {
  window.location.href = checkout.checkout_url
}

export function useSubscribe() {
  return useStartSubscriptionCheckout({ mutation: { onSuccess: goToCheckout } })
}

export function useBuyReport() {
  return useStartOneOffReportCheckout({ mutation: { onSuccess: goToCheckout } })
}

export function useCancelSubscriptionMutation() {
  const queryClient = useQueryClient()
  return useCancelSubscription({
    mutation: {
      onSuccess: async () => {
        await Promise.all([
          queryClient.invalidateQueries({ queryKey: getGetSubscriptionQueryKey() }),
          queryClient.invalidateQueries({ queryKey: getGetEntitlementsQueryKey() }),
        ])
      },
    },
  })
}
