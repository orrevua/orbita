import { useState } from 'react'
import { common, profileCopy } from '@/shared/copy'
import { lifeStageOptions, type LifeStage } from '@/shared/lib/stages'
import { Button, Card, CardTitle, ChoiceList, GentleNotice } from '@/shared/ui'
import { useChangeLifeStageMutation, useUpdateProfileMutation } from '../hooks'

/** Trocar de etapa é a métrica principal do produto: precisa ser fácil e sem perda. */
export function LifeStageSection({ current }: { current: LifeStage | null }) {
  const [editing, setEditing] = useState(false)
  const [stage, setStage] = useState<LifeStage | null>(current)
  const [suggestDisableFertility, setSuggestDisableFertility] = useState(false)
  const updateProfile = useUpdateProfileMutation()

  const change = useChangeLifeStageMutation((result) => {
    setEditing(false)
    setSuggestDisableFertility(result.suggest_disable_fertility)
  })

  return (
    <Card className="flex flex-col gap-3">
      <CardTitle>{profileCopy.stageSection.title}</CardTitle>
      <p className="text-sm text-muted">{profileCopy.stageSection.description}</p>

      {editing ? (
        <>
          <ChoiceList
            name="life_stage"
            legend={profileCopy.changeStage}
            options={lifeStageOptions}
            value={stage}
            onChange={setStage}
          />
          <div className="flex gap-2">
            <Button
              disabled={!stage || change.isPending}
              onClick={() => stage && change.mutate({ data: { life_stage: stage } })}
            >
              {change.isPending ? common.saving : common.save}
            </Button>
            <Button variant="ghost" onClick={() => setEditing(false)}>
              {common.cancel}
            </Button>
          </div>
        </>
      ) : (
        <div className="flex items-center justify-between gap-3">
          <p className="font-bold text-ink">
            {current ? lifeStageOptions.find((o) => o.value === current)?.label : '—'}
          </p>
          <Button variant="secondary" size="sm" onClick={() => setEditing(true)}>
            {profileCopy.changeStage}
          </Button>
        </div>
      )}

      {suggestDisableFertility ? (
        <GentleNotice>
          <p className="mb-3">{profileCopy.suggestDisableFertility}</p>
          <div className="flex flex-wrap gap-2">
            <Button
              size="sm"
              onClick={() => {
                updateProfile.mutate({ data: { fertility_enabled: false } })
                setSuggestDisableFertility(false)
              }}
            >
              {profileCopy.disableFertility}
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setSuggestDisableFertility(false)}>
              {profileCopy.keepFertility}
            </Button>
          </div>
        </GentleNotice>
      ) : null}
    </Card>
  )
}
