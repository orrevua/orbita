import type { ReportContentOut } from '@/shared/api/generated/model'
import { reportsCopy, todayCopy } from '@/shared/copy'
import { formatLong, formatShort } from '@/shared/lib/dates'
import { Card, CardTitle, MedicalDisclaimer } from '@/shared/ui'

type Phase = keyof typeof todayCopy.phases

/** Versão em tela do relatório. O PDF usa o template do backend. */
export function ReportContent({ content }: { content: ReportContentOut }) {
  const copy = reportsCopy.content
  return (
    <div className="flex flex-col gap-4">
      <Card>
        <CardTitle>
          {formatLong(content.period_start)} — {formatLong(content.period_end)}
        </CardTitle>
        <dl className="flex flex-wrap gap-6 pt-3">
          <div>
            <dt className="text-sm text-muted">{copy.daysLogged}</dt>
            <dd className="font-title text-2xl font-bold text-primary">{content.days_logged}</dd>
          </div>
          <div>
            <dt className="text-sm text-muted">{copy.cycleLength}</dt>
            <dd className="font-title text-2xl font-bold text-primary">
              {content.cycle_length_days}
            </dd>
          </div>
        </dl>
      </Card>

      <Card>
        <CardTitle>{copy.periods}</CardTitle>
        {content.periods.length === 0 ? (
          <p className="pt-2 text-sm text-muted">{copy.noPeriods}</p>
        ) : (
          <ul className="flex flex-col gap-1 pt-2 text-sm text-ink-2">
            {content.periods.map((period) => (
              <li key={period.start_date}>
                {formatShort(period.start_date)}
                {period.end_date ? ` – ${formatShort(period.end_date)}` : ''}
              </li>
            ))}
          </ul>
        )}
      </Card>

      <Card>
        <CardTitle>{copy.topSymptoms}</CardTitle>
        <p className="pt-2 text-sm text-ink-2">
          {content.top_symptoms.length > 0 ? content.top_symptoms.join(', ') : copy.noSymptoms}
        </p>
      </Card>

      {content.kind === 'full' ? (
        <>
          <Card>
            <CardTitle>{copy.pain}</CardTitle>
            <p className="pt-2 text-sm text-ink-2">
              {content.days_with_pain} dias com dor · média {content.average_pain ?? '—'}/10 · pico{' '}
              {content.max_pain ?? '—'}/10
            </p>
            {content.pain_by_location && content.pain_by_location.length > 0 ? (
              <ul className="flex flex-col gap-1 pt-2 text-sm text-ink-2">
                {content.pain_by_location.map((item) => (
                  <li key={item.slug}>
                    {item.label_pt}: {item.count} dias
                  </li>
                ))}
              </ul>
            ) : null}
          </Card>

          {content.pain_by_phase && content.pain_by_phase.length > 0 ? (
            <Card>
              <CardTitle>{copy.painByPhase}</CardTitle>
              <ul className="flex flex-col gap-1 pt-2 text-sm text-ink-2">
                {content.pain_by_phase.map((item) => (
                  <li key={item.phase}>
                    {todayCopy.phases[item.phase as Phase] ?? item.phase}: {item.average_level}/10
                    em {item.days} dias
                  </li>
                ))}
              </ul>
            </Card>
          ) : null}

          {content.medications && content.medications.length > 0 ? (
            <Card>
              <CardTitle>{copy.medications}</CardTitle>
              <ul className="flex flex-col gap-1 pt-2 text-sm text-ink-2">
                {content.medications.map((item) => (
                  <li key={item.slug}>
                    {item.label_pt}: {item.count} dias
                  </li>
                ))}
              </ul>
            </Card>
          ) : null}

          {content.notes && content.notes.length > 0 ? (
            <Card>
              <CardTitle>{copy.notes}</CardTitle>
              <ul className="flex flex-col gap-2 pt-2 text-sm text-ink-2">
                {content.notes.map((note) => (
                  <li key={note.date}>
                    <strong className="text-ink">{formatShort(note.date)}</strong> — {note.text}
                  </li>
                ))}
              </ul>
            </Card>
          ) : null}

          {content.questions ? (
            <Card>
              <CardTitle>{copy.questions}</CardTitle>
              <p className="whitespace-pre-line pt-2 text-sm text-ink-2">{content.questions}</p>
            </Card>
          ) : null}
        </>
      ) : null}

      <MedicalDisclaimer />
    </div>
  )
}
