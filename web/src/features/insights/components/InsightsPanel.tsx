import type { ReactNode } from 'react'
import type { InsightsOut } from '@/shared/api/generated/model'
import { insightsCopy, todayCopy } from '@/shared/copy'
import { Card, CardTitle, Column, EmptyState, MedicalDisclaimer, PageColumns } from '@/shared/ui'
import { BarList } from './BarList'
import { PainCurve } from './PainCurve'

type Phase = keyof typeof todayCopy.phases

export function InsightsPanel({
  insights,
  advancedLocked,
}: {
  insights: InsightsOut
  /** O que mostrar no lugar dos padrões por fase sem o Plus; a rota passa o paywall. */
  advancedLocked?: ReactNode
}) {
  if (insights.days_logged === 0) {
    return <EmptyState title={insightsCopy.title} description={insightsCopy.empty} />
  }

  const regularity =
    insights.cycle.is_regular === null
      ? insightsCopy.cycle.unknown
      : insights.cycle.is_regular
        ? insightsCopy.cycle.regular
        : insightsCopy.cycle.irregular

  const painStats = [
    { label: insightsCopy.pain.daysWithPain, value: insights.days_with_pain },
    { label: insightsCopy.pain.average, value: insights.average_pain ?? '—' },
    { label: insightsCopy.pain.max, value: insights.max_pain ?? '—' },
  ]

  // Colunas explícitas em vez de grade: numa grade o card curto de ciclo
  // deixava um vão da altura do card de dor ao lado dele.
  return (
    <PageColumns>
      <Column>
        <Card className="flex flex-col gap-3">
          <CardTitle>{insightsCopy.pain.title}</CardTitle>
          <dl className="flex gap-6">
            {painStats.map((stat) => (
              <div key={stat.label}>
                <dt className="text-sm text-muted">{stat.label}</dt>
                <dd className="font-title text-2xl font-bold text-ink">{stat.value}</dd>
              </div>
            ))}
          </dl>
          {insights.pain_curve.length > 0 ? (
            <>
              <h3 className="font-bold text-ink">{insightsCopy.pain.curve}</h3>
              <PainCurve points={insights.pain_curve} />
            </>
          ) : null}
          {insights.pain_by_location.length > 0 ? (
            <BarList
              title={insightsCopy.pain.byLocation}
              items={insights.pain_by_location.map((item) => ({
                label: item.label_pt,
                value: item.count,
              }))}
            />
          ) : null}
        </Card>

        {insights.symptoms.length > 0 ? (
          <Card>
            <BarList
              title={insightsCopy.symptoms.title}
              items={insights.symptoms.map((item) => ({
                label: item.label_pt,
                value: item.days,
                note: `${item.days} ${insightsCopy.symptoms.days} · ${item.average_intensity}/3`,
              }))}
            />
          </Card>
        ) : null}
      </Column>

      <Column>
        <Card>
          <CardTitle>{insightsCopy.cycle.title}</CardTitle>
          <p className="pt-2 font-title text-3xl font-extrabold text-primary">
            {insights.cycle.cycle_length_days}{' '}
            <span className="text-base font-bold">{insightsCopy.cycle.days}</span>
          </p>
          <p className="text-sm text-muted">{insightsCopy.cycle.length}</p>
          <p className="pt-2 text-sm text-ink-2">{regularity}</p>
        </Card>

        {insights.moods.length > 0 ? (
          <Card>
            <BarList
              title={insightsCopy.moods.title}
              items={insights.moods.map((item) => ({ label: item.label_pt, value: item.count }))}
            />
          </Card>
        ) : null}

        {insights.advanced_available ? (
          <Card className="flex flex-col gap-3">
            <CardTitle>{insightsCopy.advanced.title}</CardTitle>
            {insights.pain_by_phase && insights.pain_by_phase.length > 0 ? (
              <BarList
                title={insightsCopy.advanced.painByPhase}
                items={insights.pain_by_phase.map((item) => ({
                  label: todayCopy.phases[item.phase as Phase] ?? item.phase,
                  value: item.average_level,
                  note: `${item.average_level}/10 · ${item.days} dias`,
                }))}
              />
            ) : (
              <p className="text-sm text-muted">{insightsCopy.advanced.notEnough}</p>
            )}
            {insights.symptoms_by_phase && insights.symptoms_by_phase.length > 0 ? (
              <BarList
                title={insightsCopy.advanced.symptomsByPhase}
                items={insights.symptoms_by_phase.map((item) => ({
                  label: `${todayCopy.phases[item.phase as Phase] ?? item.phase} · ${item.label_pt}`,
                  value: item.days,
                }))}
              />
            ) : null}
          </Card>
        ) : (
          advancedLocked
        )}

        {insights.show_medical_disclaimer ? <MedicalDisclaimer /> : null}
      </Column>
    </PageColumns>
  )
}
