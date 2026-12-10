import { useState } from 'react'
import { useDeleteAccountMutation } from '../hooks'
import { privacyAccountCopy } from '@/shared/copy'
import { Button, Card, CardTitle, ErrorMessage, Field, TextInput } from '@/shared/ui'

/** Exclusão em dois passos: abrir a confirmação e escrever a palavra. */
export function DeleteAccountSection() {
  const [confirming, setConfirming] = useState(false)
  const [word, setWord] = useState('')
  const mutation = useDeleteAccountMutation(() => {
    window.location.href = '/'
  })
  const ready = word.trim().toUpperCase() === privacyAccountCopy.deleteConfirmWord

  return (
    <Card className="flex flex-col gap-3">
      <div>
        <CardTitle>{privacyAccountCopy.deleteTitle}</CardTitle>
        <p className="text-sm text-muted">{privacyAccountCopy.deleteDescription}</p>
      </div>

      {confirming ? (
        <div className="flex flex-col gap-3">
          <p className="text-sm font-medium">{privacyAccountCopy.deleteConfirmTitle}</p>
          <Field
            label={privacyAccountCopy.deleteConfirmLabel}
            hint={privacyAccountCopy.deleteConfirmHint}
          >
            {({ id, describedBy }) => (
              <TextInput
                id={id}
                aria-describedby={describedBy}
                value={word}
                autoComplete="off"
                onChange={(event) => setWord(event.target.value)}
              />
            )}
          </Field>
          <Button
            variant="danger"
            size="full"
            disabled={!ready || mutation.isPending}
            onClick={() => mutation.mutate({ params: { confirm: true } })}
          >
            {privacyAccountCopy.deleteConfirmAction}
          </Button>
          <Button variant="ghost" size="full" onClick={() => setConfirming(false)}>
            {privacyAccountCopy.cancel}
          </Button>
          {mutation.isError ? <ErrorMessage>{privacyAccountCopy.error}</ErrorMessage> : null}
        </div>
      ) : (
        <Button variant="ghost" size="full" onClick={() => setConfirming(true)}>
          {privacyAccountCopy.deleteAction}
        </Button>
      )}
    </Card>
  )
}
