import { useQueryClient } from '@tanstack/react-query'
import {
  getListReportsQueryKey,
  useCreateReport,
  useGetReport,
  useListReports,
} from '@/shared/api/generated/reports/reports'
import { ApiError } from '@/shared/api/fetcher'
import type { ReportSummaryOut } from '@/shared/api/generated/model'

export function useReports() {
  return useListReports()
}

export function useReport(id: string, include_notes: boolean, questions?: string) {
  return useGetReport(
    id,
    { include_notes, ...(questions ? { questions } : {}) },
    { query: { retry: false, throwOnError: false } },
  )
}

export function useCreateReportMutation(onCreated: (report: ReportSummaryOut) => void) {
  const queryClient = useQueryClient()
  return useCreateReport({
    mutation: {
      onSuccess: async (report) => {
        await queryClient.invalidateQueries({ queryKey: getListReportsQueryKey() })
        onCreated(report)
      },
    },
  })
}

export function isPaymentRequired(error: unknown): boolean {
  return error instanceof ApiError && error.isPaymentRequired
}

/**
 * O PDF é baixado com fetch (cookie de sessão) e nunca fica em storage:
 * a URL temporária é revogada logo depois.
 */
export async function downloadReportPdf(
  reportId: string,
  include_notes: boolean,
  questions?: string,
): Promise<void> {
  const params = new URLSearchParams({ include_notes: String(include_notes) })
  if (questions) params.set('questions', questions)
  const base = import.meta.env.VITE_API_URL ?? ''
  const response = await fetch(`${base}/api/v1/me/reports/${reportId}/pdf?${params}`, {
    credentials: 'include',
    headers: { 'X-Requested-With': 'XMLHttpRequest' },
  })
  if (!response.ok) throw new Error('pdf')

  const url = URL.createObjectURL(await response.blob())
  const link = document.createElement('a')
  link.href = url
  link.download = `orbita-relatorio-${reportId}.pdf`
  link.click()
  URL.revokeObjectURL(url)
}
