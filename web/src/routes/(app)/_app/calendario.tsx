// ref: protótipo, tela "Registros"
import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import {
  CalendarLegend,
  MonthGrid,
  RecentLogs,
  shiftMonth,
  useCalendar,
  useMonthLogs,
} from '@/features/calendar'
import { calendarCopy, common } from '@/shared/copy'
import { formatMonthYear, today } from '@/shared/lib/dates'
import { Button, Card, Column, Illustration, Loading, MedicalDisclaimer, PageColumns, PageHeader } from '@/shared/ui'

function CalendarRoute() {
  const navigate = useNavigate()
  const [month, setMonth] = useState(() => today().slice(0, 7))
  const calendar = useCalendar(month)
  const logs = useMonthLogs(month)

  const openDay = (date: string) => void navigate({ to: '/registro/$date', params: { date } })

  return (
    <>
      <PageHeader title={calendarCopy.title} subtitle={calendarCopy.subtitle}
        art={<Illustration src="registro.webp" width={224} height={176} className="w-24" />}
      />
      <PageColumns>
        <Column>
          <Card>
            <div className="mb-3 flex items-center justify-between">
              <Button
                variant="ghost"
                size="sm"
                aria-label={calendarCopy.previousMonth}
                onClick={() => setMonth(shiftMonth(month, -1))}
              >
                ‹
              </Button>
              <h2 className="font-title text-lg font-bold first-letter:uppercase text-ink">
                {formatMonthYear(month)}
              </h2>
              <Button
                variant="ghost"
                size="sm"
                aria-label={calendarCopy.nextMonth}
                onClick={() => setMonth(shiftMonth(month, 1))}
              >
                ›
              </Button>
            </div>

            {calendar.isPending ? (
              <Loading />
            ) : calendar.data ? (
              <>
                <MonthGrid
                  days={calendar.data.days}
                  showsFertility={calendar.data.shows_fertility}
                  onSelect={openDay}
                />
                <CalendarLegend showsFertility={calendar.data.shows_fertility} />
              </>
            ) : null}
          </Card>

          {calendar.data?.show_medical_disclaimer ? <MedicalDisclaimer /> : null}
        </Column>

        <Column>
          <section>
            <h2 className="mb-2 font-title text-lg font-bold text-ink">{calendarCopy.recent}</h2>
            {logs.isPending ? (
              <Loading label={common.loading} />
            ) : (
              <RecentLogs logs={logs.data ?? []} onSelect={openDay} />
            )}
          </section>

          <Button size="full" onClick={() => openDay(today())}>
            {calendarCopy.addLog}
          </Button>
        </Column>
      </PageColumns>
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/calendario')({ component: CalendarRoute })
