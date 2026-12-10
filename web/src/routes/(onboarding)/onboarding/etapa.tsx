// ref: protótipo, tela "Em que etapa você está?"
import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { LifeStageStep, OnboardingStep, useProfile } from '@/features/onboarding'
import { onboardingCopy } from '@/shared/copy'
import { Loading } from '@/shared/ui'

function LifeStageRoute() {
  const navigate = useNavigate()
  const { data, isPending } = useProfile()

  return (
    <OnboardingStep
      step={2}
      totalSteps={5}
      title={onboardingCopy.stage.title}
      hint={onboardingCopy.stage.hint}
    >
      {isPending || !data ? (
        <Loading />
      ) : (
        <LifeStageStep
          initial={data.life_stage ?? null}
          onDone={() => void navigate({ to: '/onboarding/contracepcao' })}
        />
      )}
    </OnboardingStep>
  )
}

export const Route = createFileRoute('/(onboarding)/onboarding/etapa')({
  component: LifeStageRoute,
})
