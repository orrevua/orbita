import { profileCopy } from '@/shared/copy'
import { conditionOptions, type Condition } from '@/shared/lib/stages'
import { Card, CardTitle, ChipGroup } from '@/shared/ui'
import { useUpdateProfileMutation } from '../hooks'

export function ConditionsSection({ current }: { current: readonly string[] }) {
  const update = useUpdateProfileMutation()
  const values = current.filter((item): item is Condition =>
    conditionOptions.some((option) => option.value === item),
  )

  return (
    <Card className="flex flex-col gap-3">
      <CardTitle>{profileCopy.conditionsSection.title}</CardTitle>
      <ChipGroup
        legend={profileCopy.conditionsSection.description}
        options={conditionOptions}
        values={values}
        onToggle={(value) =>
          update.mutate({
            data: {
              conditions: values.includes(value)
                ? values.filter((item) => item !== value)
                : [...values, value],
            },
          })
        }
      />
    </Card>
  )
}
