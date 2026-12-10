import { useState } from 'react'
import { useDeleteMyAccount } from '@/shared/api/generated/privacy/privacy'

/**
 * O export é baixado com fetch (cookie de sessão) e nunca fica em storage:
 * a URL temporária é revogada logo depois.
 */
export function useExportDownload() {
  const [pending, setPending] = useState(false)
  const [failed, setFailed] = useState(false)

  async function download() {
    setPending(true)
    setFailed(false)
    try {
      const base = import.meta.env.VITE_API_URL ?? ''
      const response = await fetch(`${base}/api/v1/me/export`, {
        credentials: 'include',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
      })
      if (!response.ok) throw new Error('export')
      const url = URL.createObjectURL(await response.blob())
      const link = document.createElement('a')
      link.href = url
      link.download = 'orbita-meus-dados.json'
      link.click()
      URL.revokeObjectURL(url)
    } catch {
      setFailed(true)
    } finally {
      setPending(false)
    }
  }

  return { download, pending, failed }
}

export function useDeleteAccountMutation(onDeleted: () => void) {
  return useDeleteMyAccount({ mutation: { onSuccess: onDeleted } })
}
