import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { DailyLogForm } from './DailyLogForm'

const mutate = vi.fn()

vi.mock('../hooks', () => ({
  useLogCatalogs: () => ({
    symptoms: [
      { slug: 'colica', label_pt: 'Cólica', category: 'dor', life_stages: ['cycling'] },
      { slug: 'fogachos', label_pt: 'Fogachos', category: 'menopausa', life_stages: ['menopause'] },
    ],
    painLocations: [{ slug: 'pelve', label_pt: 'Pelve' }],
    isPending: false,
  }),
  useSaveDailyLogMutation: () => ({ mutate, isPending: false, error: null }),
}))

function renderForm() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <DailyLogForm
        date="2026-10-02"
        isToday
        initial={undefined}
        onSaved={() => {}}
        onCancel={() => {}}
      />
    </QueryClientProvider>,
  )
}

describe('DailyLogForm', () => {
  it('só mostra os locais de dor depois de registrar dor', async () => {
    renderForm()
    expect(screen.queryByText('Pelve')).not.toBeInTheDocument()

    await userEvent.click(screen.getByTitle('Forte'))
    expect(await screen.findByText('Pelve')).toBeInTheDocument()
  })

  it('a escala de dor é anunciada por texto, não só por número', async () => {
    renderForm()
    await userEvent.click(screen.getByTitle('Moderada'))
    expect(screen.getByRole('radio', { name: '5 — Moderada' })).toBeChecked()
  })

  it('envia o registro do dia com o que foi preenchido', async () => {
    renderForm()
    await userEvent.click(screen.getByText('Regular'))
    await userEvent.click(screen.getByText('Cólica'))
    await userEvent.click(screen.getByRole('button', { name: /salvar registro/i }))

    expect(mutate).toHaveBeenCalledWith({
      day: '2026-10-02',
      data: expect.objectContaining({
        bleeding: 'medium',
        symptoms: [{ slug: 'colica', intensity: 1 }],
      }),
    })
  })
})
