import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { ContraceptionStep, OnboardingStep, useProfile } from '@/features/onboarding'
import { onboardingCopy } from '@/shared/copy'
import { Loading } from '@/shared/ui'

function ContraceptionRoute() {
  const navigate = useNavigate()
  const { data, isPending } = useProfile()

  return (
    <OnboardingStep
      step={3}
      totalSteps={5}
      title={onboardingCopy.contraception.title}
      hint={onboardingCopy.contraception.hint}
    >
      {isPending || !data ? (
        <Loading />
      ) : (
        <ContraceptionStep
          initial={data.contraception}
          onDone={() => void navigate({ to: '/onboarding/condicoes' })}
        />
      )}
    </OnboardingStep>
  )
}

export const Route = createFileRoute('/(onboarding)/onboarding/contracepcao')({
  component: ContraceptionRoute,
})
