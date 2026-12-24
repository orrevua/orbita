// ref: protótipo, tela "Início"
import { createFileRoute, Link } from '@tanstack/react-router'
import { useMe } from '@/features/auth'
import { TodayPanel, useToday } from '@/features/today'
import { todayCopy } from '@/shared/copy'
import { today as todayDate } from '@/shared/lib/dates'
import { Button, ErrorMessage, Illustration, Loading, PageHeader } from '@/shared/ui'

function TodayRoute() {
  const me = useMe()
  const { data, isPending, isError } = useToday()

  return (
    <>
      <PageHeader title={todayCopy.greeting} subtitle={me.data?.display_name}
        art={<Illustration src="inicio.webp" width={248} height={192} className="w-24" />}
      />
      {isPending ? <Loading /> : null}
      {isError ? <ErrorMessage>Não conseguimos carregar seu dia agora.</ErrorMessage> : null}
      {data ? (
        <div className="flex flex-col gap-4">
          <TodayPanel today={data} />
          <Link to="/registro/$date" params={{ date: todayDate() }}>
            <Button size="full">
              {data.has_log_today ? todayCopy.editDay : todayCopy.registerDay}
            </Button>
          </Link>
        </div>
      ) : null}
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/hoje')({ component: TodayRoute })
