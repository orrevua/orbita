import { dailyLogCopy } from '@/shared/copy'
import { Button, TextInput } from '@/shared/ui'

type Medication = { name: string; note: string | null }

export function MedicationsField({
  values,
  onChange,
}: {
  values: Medication[]
  onChange: (values: Medication[]) => void
}) {
  const update = (index: number, patch: Partial<Medication>) =>
    onChange(values.map((item, i) => (i === index ? { ...item, ...patch } : item)))

  return (
    <fieldset className="flex flex-col gap-2">
      <legend className="font-title text-base font-bold text-ink">
        {dailyLogCopy.medications.legend}
      </legend>
      {values.map((medication, index) => (
        <div key={index} className="flex flex-col gap-2 rounded-md border border-line p-3">
          <TextInput
            aria-label={`${dailyLogCopy.medications.nameLabel} ${index + 1}`}
            value={medication.name}
            placeholder={dailyLogCopy.medications.nameLabel}
            onChange={(event) => update(index, { name: event.target.value })}
          />
          <TextInput
            aria-label={`${dailyLogCopy.medications.notePlaceholder} ${index + 1}`}
            value={medication.note ?? ''}
            placeholder={dailyLogCopy.medications.notePlaceholder}
            onChange={(event) => update(index, { note: event.target.value || null })}
          />
          <Button
            type="button"
            variant="ghost"
            size="sm"
            className="self-start"
            onClick={() => onChange(values.filter((_, i) => i !== index))}
          >
            {dailyLogCopy.medications.remove}
          </Button>
        </div>
      ))}
      <Button
        type="button"
        variant="secondary"
        size="sm"
        className="self-start"
        onClick={() => onChange([...values, { name: '', note: null }])}
      >
        {dailyLogCopy.medications.add}
      </Button>
    </fieldset>
  )
}
