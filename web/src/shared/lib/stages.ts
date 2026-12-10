import { onboardingCopy } from '@/shared/copy'
import type { ChoiceOption } from '@/shared/ui'
import type {
  ProfileInContraception,
  ProfileOutLifeStage,
} from '@/shared/api/generated/model'

export type LifeStage = NonNullable<ProfileOutLifeStage>
export type Contraception = NonNullable<ProfileInContraception>

export const LIFE_STAGE_ORDER = [
  'first_cycles',
  'cycling',
  'hormonal_contraception',
  'perimenopause',
  'menopause',
  'other',
] as const satisfies readonly LifeStage[]

export const lifeStageOptions: readonly ChoiceOption<LifeStage>[] = LIFE_STAGE_ORDER.map(
  (value) => ({
    value,
    label: onboardingCopy.stages[value].label,
    description: onboardingCopy.stages[value].description,
  }),
)

export const CONTRACEPTION_ORDER = [
  'none',
  'pill',
  'ring',
  'patch',
  'injection',
  'implant',
  'iud_hormonal',
  'iud_copper',
  'condom',
  'other',
] as const satisfies readonly Contraception[]

export const contraceptionOptions: readonly ChoiceOption<Contraception>[] =
  CONTRACEPTION_ORDER.map((value) => ({
    value,
    label: onboardingCopy.contraceptions[value],
  }))

/** TODO(open-question): lista final de condições a validar com a Gabi. */
export const CONDITION_ORDER = [
  'endometriose',
  'sop',
  'adenomiose',
  'mioma',
  'tireoide',
  'outra',
] as const

export type Condition = (typeof CONDITION_ORDER)[number]

export const conditionOptions: readonly ChoiceOption<Condition>[] = CONDITION_ORDER.map(
  (value) => ({ value, label: onboardingCopy.conditionsList[value] }),
)

export function lifeStageLabel(stage: LifeStage): string {
  return onboardingCopy.stages[stage].label
}

export function contraceptionLabel(method: Contraception): string {
  return onboardingCopy.contraceptions[method]
}
