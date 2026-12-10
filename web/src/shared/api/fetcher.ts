/**
 * Cliente HTTP único do app.
 *
 * - `credentials: 'include'`: a sessão é cookie httpOnly, nunca token no browser.
 * - header `X-Requested-With`: proteção CSRF exigida pela API em toda mutação.
 * - erro padrão `{ error: { code, message } }` vira `ApiError`.
 */

export type ApiErrorBody = { error: { code: string; message: string } }

export class ApiError extends Error {
  readonly status: number
  readonly code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }

  get isUnauthenticated() {
    return this.status === 401
  }

  get isPaymentRequired() {
    return this.status === 402
  }
}

/** Em dev o Vite faz proxy de /api; em produção a origem vem do env. */
const BASE_URL = import.meta.env.VITE_API_URL ?? ''

export type ApiRequest = {
  url: string
  method: string
  params?: Record<string, unknown>
  data?: unknown
  headers?: Record<string, string>
  signal?: AbortSignal
  responseType?: 'blob'
}

function buildUrl(url: string, params?: Record<string, unknown>) {
  const search = new URLSearchParams()
  for (const [key, value] of Object.entries(params ?? {})) {
    if (value !== undefined && value !== null) search.set(key, String(value))
  }
  const query = search.toString()
  // O caminho completo (/api/v1/...) vem do client gerado pelo Orval.
  return `${BASE_URL}${url}${query ? `?${query}` : ''}`
}

export async function apiFetch<T>({
  url,
  method,
  params,
  data,
  headers,
  signal,
  responseType,
}: ApiRequest): Promise<T> {
  const response = await fetch(buildUrl(url, params), {
    method: method.toUpperCase(),
    credentials: 'include',
    signal,
    headers: {
      'X-Requested-With': 'XMLHttpRequest',
      ...(data === undefined ? {} : { 'Content-Type': 'application/json' }),
      ...headers,
    },
    body: data === undefined ? undefined : JSON.stringify(data),
  })

  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as ApiErrorBody | null
    throw new ApiError(
      response.status,
      body?.error.code ?? 'erro_inesperado',
      body?.error.message ?? 'Algo deu errado. Tente de novo em instantes.',
    )
  }

  if (responseType === 'blob') return (await response.blob()) as T
  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export default apiFetch
