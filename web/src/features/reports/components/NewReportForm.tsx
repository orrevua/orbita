import { useState } from 'react'
import type { ReportSummaryOut } from '@/shared/api/generated/model'
import { common, reportsCopy } from '@/shared/copy'
import { toIsoDate } from '@/shared/lib/dates'
import { Button, Card, CardTitle, ChoiceList, ErrorMessage, TextArea, Toggle } from '@/shared/ui'
import { useCreateReportMutation } from '../hooks'

const PRESETS = [
  { value: '30', label: reportsCopy.presets.last30 },
  { value: '90', label: reportsCopy.presets.last90 },
  { value: '180', label: reportsCopy.presets.last180 },
] as const

const KINDS = [
  { value: 'basic', label: reportsCopy.kind.basic, description: reportsCopy.kind.basicHint },
  { value: 'full', label: reportsCopy.kind.full, description: reportsCopy.kind.fullHint },
] as const

type Preset = (typeof PRESETS)[number]['value']
type Kind = (typeof KINDS)[number]['value']

export function NewReportForm({ onCreated }: { onCreated: (report: ReportSummaryOut) => void }) {
  const [preset, setPreset] = useState<Preset>('90')
  const [kind, setKind] = useState<Kind>('basic')
  const [includeNotes, setIncludeNotes] = useState(false)
  const [questions, setQuestions] = useState('')
  const create = useCreateReportMutation(onCreated)

  const submit = () => {
    const end = new Date()
    const start = new Date()
    start.setDate(end.getDate() - Number(preset))
    create.mutate({
      data: {
        kind,
        period_start: toIsoDate(start),
        period_end: toIsoDate(end),
        include_notes: includeNotes,
        questions: questions || null,
      },
    })
  }

  return (
    <Card className="flex flex-col gap-4">
      <CardTitle>{reportsCopy.newReport}</CardTitle>
      <ChoiceList
        name="period"
        legend={reportsCopy.periodLabel}
        options={PRESETS}
        value={preset}
        onChange={setPreset}
      />
      <ChoiceList
        name="kind"
        legend={reportsCopy.kind.legend}
        options={KINDS}
        value={kind}
        onChange={setKind}
      />
      {kind === 'full' ? (
        <>
          <Toggle
            label={reportsCopy.includeNotes}
            description={reportsCopy.includeNotesHint}
            checked={includeNotes}
            onChange={setIncludeNotes}
          />
          <div className="flex flex-col gap-1.5">
            <label htmlFor="report-questions" className="font-medium text-ink">
              {reportsCopy.questionsLabel}
            </label>
            <TextArea
              id="report-questions"
              placeholder={reportsCopy.questionsPlaceholder}
              value={questions}
              onChange={(event) => setQuestions(event.target.value)}
            />
          </div>
        </>
      ) : null}
      {create.error ? <ErrorMessage>{common.genericError}</ErrorMessage> : null}
      <Button size="full" disabled={create.isPending} onClick={submit}>
        {create.isPending ? common.saving : reportsCopy.create}
      </Button>
    </Card>
  )
}
