// ref: protótipo, bottom sheet "Registro do dia"
import { useState } from 'react'
import type { DailyLogOut } from '@/shared/api/generated/model'
import { common, dailyLogCopy } from '@/shared/copy'
import { formatWeekdayLong } from '@/shared/lib/dates'
import { Button, ChipGroup, ChoiceList, ErrorMessage, Scale, TextArea } from '@/shared/ui'
import { useLogCatalogs, useSaveDailyLogMutation } from '../hooks'
import { emptyDailyLog, PAIN_MIN, type DailyLogValues } from '../schemas'
import { MedicationsField } from './MedicationsField'
import { SymptomsField } from './SymptomsField'

const BLEEDING_OPTIONS = (['none', 'spotting', 'light', 'medium', 'heavy'] as const).map(
  (value) => ({ value, label: dailyLogCopy.bleeding.options[value] }),
)
const MOOD_OPTIONS = (
  ['calma', 'animada', 'irritada', 'triste', 'ansiosa', 'oscilante'] as const
).map((value) => ({ value, label: dailyLogCopy.mood.options[value] }))

export function toValues(log: DailyLogOut | undefined): DailyLogValues {
  if (!log) return emptyDailyLog
  return {
    bleeding: log.bleeding ?? null,
    pain_level: log.pain_level ?? null,
    pain_locations: log.pain_locations,
    symptoms: log.symptoms.map((s) => ({ slug: s.slug, intensity: s.intensity ?? 1 })),
    medications: log.medications.map((m) => ({ name: m.name, note: m.note ?? null })),
    mood: log.mood ?? null,
    energy: log.energy ?? null,
    libido: log.libido ?? null,
    sleep_hours: log.sleep_hours ?? null,
    sleep_quality: log.sleep_quality ?? null,
    notes: log.notes ?? null,
  }
}

type Props = {
  date: string
  isToday: boolean
  initial: DailyLogOut | undefined
  onSaved: () => void
  onCancel: () => void
}

/**
 * Feature-modelo do front: formulário completo do dia.
 * Nenhuma regra de domínio aqui — a API decide ciclo, fase e previsão.
 */
export function DailyLogForm({ date, isToday, initial, onSaved, onCancel }: Props) {
  const [values, setValues] = useState<DailyLogValues>(() => toValues(initial))
  const catalogs = useLogCatalogs()
  const save = useSaveDailyLogMutation(date, onSaved)

  const set = <K extends keyof DailyLogValues>(key: K, value: DailyLogValues[K]) =>
    setValues((current) => ({ ...current, [key]: value }))

  const toggleIn = (list: string[], value: string) =>
    list.includes(value) ? list.filter((item) => item !== value) : [...list, value]

  return (
    <form
      className="flex flex-col gap-6"
      onSubmit={(event) => {
        event.preventDefault()
        save.mutate({ day: date, data: values })
      }}
    >
      <header className="flex flex-col gap-1">
        <h1 className="text-2xl text-ink">
          {isToday ? dailyLogCopy.todayTitle : dailyLogCopy.pastTitle}
        </h1>
        <p className="text-sm text-muted">{formatWeekdayLong(date)}</p>
      </header>

      <ChoiceList
        name="bleeding"
        legend={dailyLogCopy.bleeding.legend}
        hint={dailyLogCopy.bleeding.hint}
        options={BLEEDING_OPTIONS}
        value={values.bleeding}
        onChange={(value) => set('bleeding', value)}
      />

      <Scale
        label={dailyLogCopy.pain.legend}
        optionLabels={dailyLogCopy.pain.levels}
        min={PAIN_MIN}
        value={values.pain_level}
        onChange={(value) => set('pain_level', value)}
        clearLabel={dailyLogCopy.pain.clear}
      />

      {values.pain_level !== null && values.pain_level > 0 ? (
        <ChipGroup
          legend={dailyLogCopy.pain.locations.legend}
          hint={dailyLogCopy.pain.locations.hint}
          options={catalogs.painLocations.map((p) => ({ value: p.slug, label: p.label_pt }))}
          values={values.pain_locations}
          onToggle={(slug) => set('pain_locations', toggleIn(values.pain_locations, slug))}
        />
      ) : null}

      <SymptomsField
        symptoms={catalogs.symptoms}
        values={values.symptoms}
        onChange={(symptoms) => set('symptoms', symptoms)}
      />

      <ChoiceList
        name="mood"
        legend={dailyLogCopy.mood.legend}
        hint={dailyLogCopy.mood.hint}
        options={MOOD_OPTIONS}
        value={values.mood}
        onChange={(value) => set('mood', value)}
      />

      <Scale
        label={dailyLogCopy.energy.legend}
        optionLabels={dailyLogCopy.energy.levels}
        min={1}
        value={values.energy}
        onChange={(value) => set('energy', value)}
      />

      <Scale
        label={dailyLogCopy.libido.legend}
        optionLabels={dailyLogCopy.libido.levels}
        min={1}
        value={values.libido}
        onChange={(value) => set('libido', value)}
      />

      <Scale
        label={dailyLogCopy.sleep.qualityLegend}
        optionLabels={dailyLogCopy.sleep.qualityLevels}
        min={1}
        value={values.sleep_quality}
        onChange={(value) => set('sleep_quality', value)}
      />

      <MedicationsField
        values={values.medications}
        onChange={(medications) => set('medications', medications)}
      />

      <div className="flex flex-col gap-1.5">
        <label htmlFor="daily-log-notes" className="font-title text-base font-bold text-ink">
          {dailyLogCopy.notes.legend}
        </label>
        <p id="daily-log-notes-hint" className="text-sm text-muted">
          {dailyLogCopy.notes.hint}
        </p>
        <TextArea
          id="daily-log-notes"
          aria-describedby="daily-log-notes-hint"
          placeholder={dailyLogCopy.notes.placeholder}
          value={values.notes ?? ''}
          onChange={(event) => set('notes', event.target.value || null)}
        />
      </div>

      {save.error ? <ErrorMessage>{common.genericError}</ErrorMessage> : null}

      <div className="flex flex-col gap-2">
        <Button type="submit" size="full" disabled={save.isPending}>
          {save.isPending ? common.saving : dailyLogCopy.save}
        </Button>
        <Button type="button" variant="ghost" size="full" onClick={onCancel}>
          {dailyLogCopy.closeWithoutSaving}
        </Button>
      </div>
    </form>
  )
}
