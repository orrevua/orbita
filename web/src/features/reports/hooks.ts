import { useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import {
  getListReportsQueryKey,
  useCreateReport,
  useGetReport,
  useListReports,
} from '@/shared/api/generated/reports/reports'
import { ApiError, type ApiErrorBody } from '@/shared/api/fetcher'
import { reportsCopy } from '@/shared/copy'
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
 *
 * O link precisa estar no documento e a revogação precisa esperar um tique:
 * revogar na mesma volta do `click()` cancela o download no Firefox e no Safari.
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
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as ApiErrorBody | null
    throw new ApiError(
      response.status,
      body?.error.code ?? 'pdf_falhou',
      body?.error.message ?? reportsCopy.pdfError,
    )
  }

  const url = URL.createObjectURL(await response.blob())
  const link = document.createElement('a')
  link.href = url
  link.download = `orbita-relatorio-${reportId}.pdf`
  link.rel = 'noopener'
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 0)
}

/** Estado do botão de PDF: a pessoa precisa ver que algo aconteceu. */
export function usePdfDownload(reportId: string) {
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function download(includeNotes: boolean, questions?: string) {
    setPending(true)
    setError(null)
    try {
      await downloadReportPdf(reportId, includeNotes, questions)
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : reportsCopy.pdfError)
    } finally {
      setPending(false)
    }
  }

  return { download, pending, error }
}
