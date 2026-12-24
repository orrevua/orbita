import { useState } from 'react'
import { common, onboardingCopy } from '@/shared/copy'
import { Button, ChoiceList, Illustration } from '@/shared/ui'
import { useSaveProfile } from '../hooks'
import { lifeStageOptions, type LifeStage } from '@/shared/lib/stages'

// `other` não tem ilustração: a opção aparece só com texto.
const STAGE_ART: Partial<Record<LifeStage, { width: number; height: number }>> = {
  first_cycles: { width: 174, height: 140 },
  cycling: { width: 134, height: 140 },
  hormonal_contraception: { width: 104, height: 140 },
  perimenopause: { width: 110, height: 140 },
  menopause: { width: 128, height: 140 },
}

const options = lifeStageOptions.map((option) => {
  const art = STAGE_ART[option.value]
  return art
    ? {
        ...option,
        icon: (
          <Illustration
            src={`etapa-${option.value}.webp`}
            width={art.width}
            height={art.height}
            className="h-14 w-auto shrink-0"
          />
        ),
      }
    : option
})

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
        options={options}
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
