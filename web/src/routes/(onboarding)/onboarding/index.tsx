import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { ConsentForm } from '@/features/consent'
import { OnboardingStep } from '@/features/onboarding'
import { consentCopy } from '@/shared/copy'

const TOTAL_STEPS = 5

function ConsentStepRoute() {
  const navigate = useNavigate()
  return (
    <OnboardingStep
      step={1}
      totalSteps={TOTAL_STEPS}
      title={consentCopy.title}
      hint={consentCopy.subtitle}
    >
      <ConsentForm onDone={() => void navigate({ to: '/onboarding/etapa' })} />
    </OnboardingStep>
  )
}

export const Route = createFileRoute('/(onboarding)/onboarding/')({ component: ConsentStepRoute })
