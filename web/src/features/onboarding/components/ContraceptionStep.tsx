import { useState } from 'react'
import { common, onboardingCopy } from '@/shared/copy'
import { Button, ChoiceList } from '@/shared/ui'
import { useSaveProfile } from '../hooks'
import { contraceptionOptions, type Contraception } from '@/shared/lib/stages'

export function ContraceptionStep({
  initial,
  onDone,
}: {
  initial: Contraception
  onDone: () => void
}) {
  const [method, setMethod] = useState<Contraception>(initial)
  const save = useSaveProfile(onDone)

  return (
    <div className="flex flex-col gap-5">
      <ChoiceList
        name="contraception"
        legend={onboardingCopy.contraception.title}
        hint={onboardingCopy.contraception.hint}
        legendHidden
        options={contraceptionOptions}
        value={method}
        onChange={setMethod}
      />
      <Button
        size="full"
        disabled={save.isPending}
        onClick={() => save.mutate({ data: { contraception: method } })}
      >
        {save.isPending ? common.saving : common.continue}
      </Button>
    </div>
  )
}
