import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { BrowserRouter } from 'react-router-dom'
import NoteTracking from '@/pages/notas/NoteTracking'

vi.mock('@/lib/api', () => ({
  default: {
    get: vi.fn(),
  },
}))

const mockApi = (await import('@/lib/api')).default

describe('NoteTracking', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders the tracking search form', () => {
    render(
      <BrowserRouter>
        <NoteTracking />
      </BrowserRouter>
    )
    expect(screen.getByText(/Seguimiento de Notas/i)).toBeTruthy()
    expect(screen.getByText('Consultar')).toBeTruthy()
  })

  it('shows error when tracking number not found', async () => {
    ;(mockApi.get as ReturnType<typeof vi.fn>).mockRejectedValueOnce(new Error('not found'))

    render(
      <BrowserRouter>
        <NoteTracking />
      </BrowserRouter>
    )

    const input = screen.getByPlaceholderText(/NOTA-/i)
    await userEvent.type(input, 'NOTA-9999-XXXX')

    const button = screen.getByText('Consultar')
    await userEvent.click(button)

    await waitFor(() => {
      expect(screen.getByText(/no se encontro/i)).toBeTruthy()
    })
  })
})
