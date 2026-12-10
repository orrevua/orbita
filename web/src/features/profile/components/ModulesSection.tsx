import { legal, onboardingCopy, profileCopy } from '@/shared/copy'
import { Card, CardTitle, Toggle } from '@/shared/ui'
import { useUpdateProfileMutation } from '../hooks'

export function ModulesSection({
  fertilityEnabled,
  predictionsEnabled,
  showPredictionsToggle,
}: {
  fertilityEnabled: boolean
  predictionsEnabled: boolean
  showPredictionsToggle: boolean
}) {
  const update = useUpdateProfileMutation()

  return (
    <Card className="flex flex-col gap-2">
      <CardTitle>{profileCopy.modulesSection.title}</CardTitle>
      <p className="text-sm text-muted">{profileCopy.modulesSection.description}</p>
      <Toggle
        label={onboardingCopy.modules.fertility.label}
        description={onboardingCopy.modules.fertility.description}
        checked={fertilityEnabled}
        disabled={update.isPending}
        onChange={(value) => update.mutate({ data: { fertility_enabled: value } })}
      />
      {showPredictionsToggle ? (
        <Toggle
          label={onboardingCopy.modules.predictions.label}
          description={onboardingCopy.modules.predictions.description}
          checked={predictionsEnabled}
          disabled={update.isPending}
          onChange={(value) => update.mutate({ data: { predictions_enabled: value } })}
        />
      ) : null}
      {fertilityEnabled ? <p className="text-xs text-muted">{legal.medicalDisclaimer}</p> : null}
    </Card>
  )
}
