import { useGetCalendar } from '@/shared/api/generated/cycles/cycles'
import { useListDailyLogSummaries } from '@/shared/api/generated/tracking/tracking'

export function useCalendar(month: string) {
  return useGetCalendar({ month }, { query: { staleTime: 60_000 } })
}

export function useMonthLogs(month: string) {
  const start = `${month}-01`
  const [year, monthNumber] = month.split('-').map(Number)
  const lastDay = new Date(year ?? 0, monthNumber ?? 1, 0).getDate()
  return useListDailyLogSummaries(
    { start, end: `${month}-${String(lastDay).padStart(2, '0')}` },
    { query: { staleTime: 60_000 } },
  )
}

export function shiftMonth(month: string, delta: number): string {
  const [year, monthNumber] = month.split('-').map(Number)
  const date = new Date(year ?? 0, (monthNumber ?? 1) - 1 + delta, 1)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
}
