import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { SignUpForm } from './SignUpForm'

const mutate = vi.fn()
vi.mock('../hooks', () => ({
  useSignUpMutation: () => ({ mutate, isPending: false, error: null }),
}))

function renderForm() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <SignUpForm />
    </QueryClientProvider>,
  )
}

describe('SignUpForm', () => {
  it('mostra erro em PT-BR quando o e-mail não é válido', async () => {
    renderForm()
    await userEvent.type(screen.getByLabelText(/como você prefere ser chamada/i), 'Alex')
    await userEvent.type(screen.getByLabelText(/e-mail/i), 'nao-e-email')
    await userEvent.type(screen.getByLabelText(/senha/i), 'senha-forte-123')
    await userEvent.click(screen.getByRole('button', { name: /criar conta/i }))

    expect(await screen.findByText('Escreva um e-mail válido.')).toBeInTheDocument()
    expect(mutate).not.toHaveBeenCalled()
  })

  it('envia os dados quando o formulário está válido', async () => {
    renderForm()
    await userEvent.type(screen.getByLabelText(/como você prefere ser chamada/i), 'Alex')
    await userEvent.type(screen.getByLabelText(/e-mail/i), 'alex@exemplo.com')
    await userEvent.type(screen.getByLabelText(/senha/i), 'senha-forte-123')
    await userEvent.click(screen.getByRole('button', { name: /criar conta/i }))

    expect(mutate).toHaveBeenCalledWith({
      data: { display_name: 'Alex', email: 'alex@exemplo.com', password: 'senha-forte-123' },
    })
  })
})
