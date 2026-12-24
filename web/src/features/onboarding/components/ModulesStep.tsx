import { useState } from 'react'
import { common, legal, onboardingCopy } from '@/shared/copy'
import { Button, Card, Illustration, Toggle } from '@/shared/ui'
import { useSaveProfile } from '../hooks'

/** Fertilidade começa desligada: é uma decisão de produto, não um default técnico. */
export function ModulesStep({
  initialFertility,
  initialPredictions,
  showPredictionsToggle,
  onDone,
}: {
  initialFertility: boolean
  initialPredictions: boolean
  showPredictionsToggle: boolean
  onDone: () => void
}) {
  const [fertility, setFertility] = useState(initialFertility)
  const [predictions, setPredictions] = useState(initialPredictions)
  const save = useSaveProfile(onDone)

  return (
    <div className="flex flex-col gap-5">
      <Illustration src="modulos.webp" width={380} height={340} className="mx-auto w-40" />
      <Card className="flex flex-col gap-1">
        <Toggle
          label={onboardingCopy.modules.fertility.label}
          description={onboardingCopy.modules.fertility.description}
          checked={fertility}
          onChange={setFertility}
        />
        {showPredictionsToggle ? (
          <Toggle
            label={onboardingCopy.modules.predictions.label}
            description={onboardingCopy.modules.predictions.description}
            checked={predictions}
            onChange={setPredictions}
          />
        ) : null}
      </Card>
      {fertility ? <p className="text-sm text-muted">{legal.medicalDisclaimer}</p> : null}
      <Button
        size="full"
        disabled={save.isPending}
        onClick={() =>
          save.mutate({
            data: { fertility_enabled: fertility, predictions_enabled: predictions },
          })
        }
      >
        {save.isPending ? common.saving : onboardingCopy.modules.finish}
      </Button>
    </div>
  )
}
