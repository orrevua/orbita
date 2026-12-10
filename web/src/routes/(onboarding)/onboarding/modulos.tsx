// ref: protótipo, tela "Ative só o que fizer sentido para você agora"
import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { ModulesStep, OnboardingStep, useProfile } from '@/features/onboarding'
import { onboardingCopy } from '@/shared/copy'
import { Loading } from '@/shared/ui'

function ModulesRoute() {
  const navigate = useNavigate()
  const { data, isPending } = useProfile()

  return (
    <OnboardingStep
      step={5}
      totalSteps={5}
      title={onboardingCopy.modules.title}
      hint={onboardingCopy.modules.hint}
    >
      {isPending || !data ? (
        <Loading />
      ) : (
        <ModulesStep
          initialFertility={data.fertility_enabled}
          initialPredictions={data.predictions_enabled}
          showPredictionsToggle={data.life_stage === 'other'}
          onDone={() => void navigate({ to: '/hoje' })}
        />
      )}
    </OnboardingStep>
  )
}

export const Route = createFileRoute('/(onboarding)/onboarding/modulos')({
  component: ModulesRoute,
})
