// ref: protótipo, tela "Início"
import type { TodayOut } from '@/shared/api/generated/model'
import { todayCopy } from '@/shared/copy'
import { formatDayMonth } from '@/shared/lib/dates'
import { Card, GentleNotice, MedicalDisclaimer } from '@/shared/ui'
import { CycleRing } from './CycleRing'

type Notice = keyof typeof todayCopy.notices
type Focus = keyof typeof todayCopy.focus
type Phase = keyof typeof todayCopy.phases

/**
 * Tudo o que aparece aqui vem pronto da API: fase, previsão e avisos já chegam
 * adaptados à etapa. O front só escolhe o texto.
 */
export function TodayPanel({ today }: { today: TodayOut }) {
  const prediction = today.prediction
  const hasFertility = prediction !== null && 'ovulation_date' in prediction

  return (
    <div className="flex flex-col gap-4 lg:grid lg:auto-rows-min lg:grid-cols-2 lg:items-start">
      {today.phase || prediction ? (
        <Card className="flex flex-col items-center gap-3">
          {today.phase ? (
            <CycleRing
              cycleDay={today.phase.cycle_day}
              cycleLength={today.stats?.cycle_length_days ?? 28}
              phaseLabel={todayCopy.phases[today.phase.phase as Phase]}
            />
          ) : null}

          {prediction ? (
            <div className="flex flex-col items-center gap-1 text-center">
              <p className="text-sm text-muted">{todayCopy.nextPeriod}</p>
              <p className="font-title text-xl font-bold text-ink">
                {formatDayMonth(prediction.next_period_start)} –{' '}
                {formatDayMonth(prediction.next_period_end)}
              </p>
              <p className="text-sm text-muted">{todayCopy.confidence[prediction.confidence]}</p>
            </div>
          ) : null}

          {hasFertility ? (
            <div className="w-full rounded-md bg-lilac-bg p-3 text-sm text-lilac">
              <p>
                {todayCopy.fertility.ovulation}: {formatDayMonth(prediction.ovulation_date)}
              </p>
              <p>
                {todayCopy.fertility.window}: {formatDayMonth(prediction.fertile_window_start)} –{' '}
                {formatDayMonth(prediction.fertile_window_end)}
              </p>
            </div>
          ) : null}
        </Card>
      ) : null}

      {today.months_since_last_period !== null ? (
        <Card>
          <p className="font-title text-3xl font-extrabold text-primary">
            {today.months_since_last_period}
          </p>
          <p className="text-sm text-muted">{todayCopy.monthsSinceLastPeriod}</p>
        </Card>
      ) : null}

      {today.notices.map((notice) => (
        <GentleNotice key={notice}>{todayCopy.notices[notice as Notice]}</GentleNotice>
      ))}

      <p className="rounded-lg bg-olive-bg p-4 text-sm text-olive">
        {todayCopy.focus[today.focus as Focus] ?? todayCopy.focus.registro}
      </p>

      {today.show_medical_disclaimer ? <MedicalDisclaimer /> : null}
    </div>
  )
}
