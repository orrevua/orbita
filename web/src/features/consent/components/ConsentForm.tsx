import { useQueryClient } from '@tanstack/react-query'
import { Link } from '@tanstack/react-router'
import { useState } from 'react'
import { getGetMeQueryKey } from '@/shared/api/generated/auth/auth'
import { useSetConsents } from '@/shared/api/generated/consent/consent'
import { common, consentCopy, legal } from '@/shared/copy'
import { Button, Card, ErrorMessage, Toggle } from '@/shared/ui'

/** Consentimento granular: uso pessoal (obrigatório) e pesquisa (opcional). */
export function ConsentForm({ onDone }: { onDone: () => void }) {
  const queryClient = useQueryClient()
  const [personalUse, setPersonalUse] = useState(false)
  const [research, setResearch] = useState(false)
  const [showRequired, setShowRequired] = useState(false)

  const mutation = useSetConsents({
    mutation: {
      onSuccess: async () => {
        await queryClient.invalidateQueries({ queryKey: getGetMeQueryKey() })
        onDone()
      },
    },
  })

  return (
    <form
      className="flex flex-col gap-5"
      onSubmit={(event) => {
        event.preventDefault()
        if (!personalUse) return setShowRequired(true)
        mutation.mutate({ data: { personal_use: personalUse, research } })
      }}
    >
      <Card className="flex flex-col gap-2">
        <Toggle
          label={consentCopy.personalUse.label}
          description={consentCopy.personalUse.description}
          checked={personalUse}
          onChange={(value) => {
            setPersonalUse(value)
            if (value) setShowRequired(false)
          }}
        />
      </Card>
      <Card className="flex flex-col gap-2">
        <Toggle
          label={consentCopy.research.label}
          description={consentCopy.research.description}
          checked={research}
          onChange={setResearch}
        />
      </Card>

      <p className="text-sm text-muted">{legal.privacyPromise}</p>
      <div className="flex flex-wrap gap-4 text-sm">
        <Link to="/termos" className="font-medium text-primary underline">
          {consentCopy.readTerms}
        </Link>
        <Link to="/privacidade" className="font-medium text-primary underline">
          {consentCopy.readPrivacy}
        </Link>
      </div>

      {showRequired ? <ErrorMessage>{consentCopy.requiredWarning}</ErrorMessage> : null}
      {mutation.error ? <ErrorMessage>{common.genericError}</ErrorMessage> : null}

      <Button type="submit" size="full" disabled={mutation.isPending}>
        {mutation.isPending ? common.saving : consentCopy.submit}
      </Button>
    </form>
  )
}
