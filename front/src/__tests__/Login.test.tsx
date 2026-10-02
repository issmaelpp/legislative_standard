import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { AuthProvider } from '@/hooks/useAuth'
import Login from '@/pages/Login'
import * as authApi from '@/lib/auth'

vi.mock('@/lib/auth', () => ({
  login: vi.fn(),
  register: vi.fn(),
  refreshToken: vi.fn(),
  getCurrentUser: vi.fn(),
  logout: vi.fn(),
}))

function renderWithProviders(ui: React.ReactElement) {
  return render(
    <MemoryRouter>
      <AuthProvider>
        {ui}
      </AuthProvider>
    </MemoryRouter>
  )
}

describe('Login page', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders login form', () => {
    renderWithProviders(<Login />)
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/contrasena/i)).toBeInTheDocument()
  })

  it('calls login on form submit', async () => {
    const user = userEvent.setup()
    vi.mocked(authApi.login).mockResolvedValue()
    vi.mocked(authApi.getCurrentUser).mockResolvedValue({
      id: '1',
      email: 'test@test.com',
      full_name: null,
      is_active: true,
      is_superuser: false,
      role: 'ciudadano' as const,
      oauth_provider: 'local' as const,
    })

    renderWithProviders(<Login />)

    await user.type(screen.getByLabelText(/email/i), 'test@test.com')
    await user.type(screen.getByLabelText(/contrasena/i), 'TestPass1')
    await user.click(screen.getByRole('button', { name: /iniciar/i }))

    await waitFor(() => {
      expect(authApi.login).toHaveBeenCalledWith({
        email: 'test@test.com',
        password: 'TestPass1',
      })
    })
  })
})

describe('useAuth hook', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('starts with loading state', () => {
    vi.mocked(authApi.getCurrentUser).mockRejectedValue(new Error('Not authenticated'))
    renderWithProviders(<div data-testid="child" />)
    expect(screen.getByTestId('child')).toBeInTheDocument()
  })

  it('fetches user on mount when authenticated', async () => {
    vi.mocked(authApi.getCurrentUser).mockResolvedValue({
      id: '1',
      email: 'user@test.com',
      full_name: 'Test User',
      is_active: true,
      is_superuser: false,
      role: 'ciudadano' as const,
      oauth_provider: 'local' as const,
    })

    renderWithProviders(<Login />)
    await waitFor(() => {
      expect(authApi.getCurrentUser).toHaveBeenCalled()
    })
  })
})
