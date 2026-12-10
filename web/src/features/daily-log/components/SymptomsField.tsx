import type { SymptomOut } from '@/shared/api/generated/model'
import { dailyLogCopy } from '@/shared/copy'
import { ChipGroup } from '@/shared/ui'

type LoggedSymptom = { slug: string; intensity: number }

/** Sintomas vêm do catálogo filtrado pela etapa: nada de lista fixa no front. */
export function SymptomsField({
  symptoms,
  values,
  onChange,
}: {
  symptoms: SymptomOut[]
  values: LoggedSymptom[]
  onChange: (values: LoggedSymptom[]) => void
}) {
  if (symptoms.length === 0) {
    return <p className="text-sm text-muted">{dailyLogCopy.symptoms.empty}</p>
  }

  const selected = values.map((item) => item.slug)

  return (
    <ChipGroup
      legend={dailyLogCopy.symptoms.legend}
      hint={dailyLogCopy.symptoms.hint}
      options={symptoms.map((symptom) => ({ value: symptom.slug, label: symptom.label_pt }))}
      values={selected}
      onToggle={(slug) =>
        onChange(
          selected.includes(slug)
            ? values.filter((item) => item.slug !== slug)
            : [...values, { slug, intensity: 1 }],
        )
      }
    />
  )
}
