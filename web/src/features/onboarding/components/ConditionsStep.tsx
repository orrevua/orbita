import { useState } from 'react'
import { common, onboardingCopy } from '@/shared/copy'
import { Button, ChipGroup } from '@/shared/ui'
import { useSaveProfile } from '../hooks'
import { conditionOptions, type Condition } from '@/shared/lib/stages'

export function ConditionsStep({
  initial,
  onDone,
}: {
  initial: readonly Condition[]
  onDone: () => void
}) {
  const [conditions, setConditions] = useState<Condition[]>([...initial])
  const save = useSaveProfile(onDone)

  const toggle = (value: Condition) =>
    setConditions((current) =>
      current.includes(value) ? current.filter((item) => item !== value) : [...current, value],
    )

  return (
    <div className="flex flex-col gap-5">
      <ChipGroup
        legend={onboardingCopy.conditions.title}
        hint={onboardingCopy.conditions.hint}
        legendHidden
        options={conditionOptions}
        values={conditions}
        onToggle={toggle}
      />
      <div className="flex flex-col gap-2">
        <Button
          size="full"
          disabled={save.isPending}
          onClick={() => save.mutate({ data: { conditions } })}
        >
          {save.isPending ? common.saving : common.continue}
        </Button>
        <Button variant="ghost" size="full" onClick={onDone} disabled={save.isPending}>
          {onboardingCopy.conditions.none}
        </Button>
      </div>
    </div>
  )
}
