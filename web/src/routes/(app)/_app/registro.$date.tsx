// ref: protótipo, bottom sheet "Registro do dia"
import { createFileRoute, useNavigate } from '@tanstack/react-router'
import { DailyLogForm, isNotFound, useDailyLog } from '@/features/daily-log'
import { ErrorMessage, Loading } from '@/shared/ui'
import { today } from '@/shared/lib/dates'

function DailyLogRoute() {
  const { date } = Route.useParams()
  const navigate = useNavigate()
  const { data, isPending, error } = useDailyLog(date)

  const goBack = () => void navigate({ to: '/calendario' })

  if (isPending) return <Loading />
  if (error && !isNotFound(error)) {
    return <ErrorMessage>Não conseguimos abrir esse dia agora.</ErrorMessage>
  }

  return (
    <DailyLogForm
      date={date}
      isToday={date === today()}
      initial={data}
      onSaved={goBack}
      onCancel={goBack}
    />
  )
}

export const Route = createFileRoute('/(app)/_app/registro/$date')({ component: DailyLogRoute })
