import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'

/** Data do dia no formato `yyyy-MM-dd`, que é o que a API usa. */
export function toIsoDate(date: Date): string {
  return format(date, 'yyyy-MM-dd')
}

export function fromIsoDate(value: string): Date {
  return parseISO(value)
}

export function today(): string {
  return toIsoDate(new Date())
}

export function formatLong(value: string): string {
  return format(parseISO(value), "d 'de' MMMM 'de' yyyy", { locale: ptBR })
}

export function formatDayMonth(value: string): string {
  return format(parseISO(value), "d 'de' MMMM", { locale: ptBR })
}

export function formatShort(value: string): string {
  return format(parseISO(value), 'd MMM', { locale: ptBR })
}

export function formatWeekdayLong(value: string): string {
  return format(parseISO(value), "EEEE, d 'de' MMMM", { locale: ptBR })
}

export function formatMonthYear(value: string): string {
  return format(parseISO(`${value}-01`), "MMMM 'de' yyyy", { locale: ptBR })
}
