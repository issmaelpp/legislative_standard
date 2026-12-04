import { describe, it, expect, vi, beforeEach } from 'vitest'
import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { AuthProvider } from '@/hooks/useAuth'
import { useAuth } from '@/hooks/useAuthContext'
import Login from '@/pages/Login'
import * as authApi from '@/lib/auth'

vi.mock('@/lib/auth', () => ({
  login: vi.fn(),
  register: vi.fn(),
  refreshToken: vi.fn(),
  getCurrentUser: vi.fn(),
  logout: vi.fn(),
}))

function AuthLoadingStatus() {
  const { isLoading } = useAuth()
  return <span data-testid="auth-loading">{isLoading ? 'loading' : 'ready'}</span>
}

function renderWithProviders(ui: React.ReactElement) {
  return render(
    <MemoryRouter>
      <AuthProvider>
        <AuthLoadingStatus />
        {ui}
      </AuthProvider>
    </MemoryRouter>
  )
}

async function waitForAuthReady() {
  await waitFor(() => {
    expect(screen.getByTestId('auth-loading')).toHaveTextContent('ready')
  })
}

describe('Login page', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(authApi.getCurrentUser).mockRejectedValue(new Error('Not authenticated'))
  })

  it('renders login form', async () => {
    renderWithProviders(<Login />)
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/contrasena/i)).toBeInTheDocument()
    await waitForAuthReady()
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
    await waitForAuthReady()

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
    vi.mocked(authApi.getCurrentUser).mockRejectedValue(new Error('Not authenticated'))
  })

  it('starts with loading state', async () => {
    let rejectCurrentUser!: (error: Error) => void
    const currentUserRequest = new Promise<never>((_, reject) => {
      rejectCurrentUser = reject
    })
    vi.mocked(authApi.getCurrentUser).mockReturnValue(currentUserRequest)

    renderWithProviders(<div data-testid="child" />)
    expect(screen.getByTestId('child')).toBeInTheDocument()
    expect(screen.getByTestId('auth-loading')).toHaveTextContent('loading')

    await act(async () => {
      rejectCurrentUser(new Error('Not authenticated'))
      await currentUserRequest.catch(() => undefined)
    })
    expect(screen.getByTestId('auth-loading')).toHaveTextContent('ready')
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
    await waitForAuthReady()
  })
})
