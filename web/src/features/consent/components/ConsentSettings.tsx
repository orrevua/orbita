import { useQueryClient } from '@tanstack/react-query'
import {
  getGetConsentsQueryKey,
  useGetConsents,
  useUpdateConsent,
} from '@/shared/api/generated/consent/consent'
import { consentCopy } from '@/shared/copy'
import { Card, Loading, Toggle } from '@/shared/ui'

/** Nas configurações, a pessoa revoga ou concede a qualquer momento. */
export function ConsentSettings() {
  const queryClient = useQueryClient()
  const { data, isPending } = useGetConsents()
  const mutation = useUpdateConsent({
    mutation: {
      onSuccess: (state) => queryClient.setQueryData(getGetConsentsQueryKey(), state),
    },
  })

  if (isPending || !data) return <Loading />

  return (
    <Card className="flex flex-col gap-2">
      <Toggle
        label={consentCopy.research.label}
        description={consentCopy.research.description}
        checked={data.research}
        disabled={mutation.isPending}
        onChange={(granted) => mutation.mutate({ data: { purpose: 'research', granted } })}
      />
      <p className="text-xs text-muted">
        {consentCopy.personalUse.label} · {data.personal_use ? 'ativo' : 'desligado'}
      </p>
    </Card>
  )
}
