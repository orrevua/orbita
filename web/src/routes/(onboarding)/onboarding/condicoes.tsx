import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { ConditionsStep, OnboardingStep, useProfile } from '@/features/onboarding'
import { onboardingCopy } from '@/shared/copy'
import type { Condition } from '@/shared/lib/stages'
import { Loading } from '@/shared/ui'

function ConditionsRoute() {
  const navigate = useNavigate()
  const { data, isPending } = useProfile()

  return (
    <OnboardingStep
      step={4}
      totalSteps={5}
      title={onboardingCopy.conditions.title}
      hint={onboardingCopy.conditions.hint}
    >
      {isPending || !data ? (
        <Loading />
      ) : (
        <ConditionsStep
          initial={data.conditions as Condition[]}
          onDone={() => void navigate({ to: '/onboarding/modulos' })}
        />
      )}
    </OnboardingStep>
  )
}

export const Route = createFileRoute('/(onboarding)/onboarding/condicoes')({
  component: ConditionsRoute,
})
