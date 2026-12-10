import { profileCopy } from '@/shared/copy'
import { contraceptionOptions, type Contraception } from '@/shared/lib/stages'
import { Card, CardTitle, ChoiceList } from '@/shared/ui'
import { useUpdateProfileMutation } from '../hooks'

export function ContraceptionSection({ current }: { current: Contraception }) {
  const update = useUpdateProfileMutation()
  return (
    <Card className="flex flex-col gap-3">
      <CardTitle>{profileCopy.contraceptionSection.title}</CardTitle>
      <ChoiceList
        name="contraception"
        legend={profileCopy.contraceptionSection.description}
        options={contraceptionOptions}
        value={current}
        onChange={(value) => update.mutate({ data: { contraception: value } })}
      />
    </Card>
  )
}
