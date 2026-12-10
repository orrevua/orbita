import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { DeleteAccountSection } from './DeleteAccountSection'

const mutate = vi.fn()

vi.mock('../hooks', () => ({
  useDeleteAccountMutation: () => ({ mutate, isPending: false, isError: false }),
}))

describe('DeleteAccountSection', () => {
  beforeEach(() => mutate.mockClear())

  it('só apaga depois de abrir a confirmação e escrever a palavra', async () => {
    const user = userEvent.setup()
    render(<DeleteAccountSection />)

    expect(screen.queryByRole('button', { name: 'Apagar para sempre' })).not.toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Quero apagar minha conta' }))
    const confirm = screen.getByRole('button', { name: 'Apagar para sempre' })
    expect(confirm).toBeDisabled()

    await user.type(screen.getByLabelText('Confirmação'), 'apagar')
    expect(confirm).toBeEnabled()

    await user.click(confirm)
    expect(mutate).toHaveBeenCalledWith({ params: { confirm: true } })
  })

  it('volta sem apagar quando a pessoa desiste', async () => {
    const user = userEvent.setup()
    render(<DeleteAccountSection />)

    await user.click(screen.getByRole('button', { name: 'Quero apagar minha conta' }))
    await user.click(screen.getByRole('button', { name: 'Voltar' }))

    expect(screen.queryByRole('button', { name: 'Apagar para sempre' })).not.toBeInTheDocument()
    expect(mutate).not.toHaveBeenCalled()
  })
})
