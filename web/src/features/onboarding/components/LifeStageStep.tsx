import { useState } from 'react'
import { common, onboardingCopy } from '@/shared/copy'
import { Button, ChoiceList } from '@/shared/ui'
import { useSaveProfile } from '../hooks'
import { lifeStageOptions, type LifeStage } from '@/shared/lib/stages'

export function LifeStageStep({
  initial,
  onDone,
}: {
  initial: LifeStage | null
  onDone: () => void
}) {
  const [stage, setStage] = useState<LifeStage | null>(initial)
  const save = useSaveProfile(onDone)

  return (
    <div className="flex flex-col gap-5">
      <p className="rounded-md bg-olive-bg p-3 text-sm text-ink-2">
        {onboardingCopy.stage.privacy}
      </p>
      <ChoiceList
        name="life_stage"
        legend={onboardingCopy.stage.title}
        hint={onboardingCopy.stage.hint}
        legendHidden
        options={lifeStageOptions}
        value={stage}
        onChange={setStage}
      />
      <Button
        size="full"
        disabled={!stage || save.isPending}
        onClick={() => stage && save.mutate({ data: { life_stage: stage } })}
      >
        {save.isPending ? common.saving : common.continue}
      </Button>
    </div>
  )
}
