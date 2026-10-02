import { createContext, useContext, useEffect, useState, useCallback, type ReactNode } from 'react'
import * as authApi from '@/lib/auth'
import type { User, Role, Permission } from '@/types'
import { ROLE_PERMISSIONS } from '@/types'

interface AuthState {
  user: User | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName?: string) => Promise<void>
  logout: () => Promise<void>
  hasPermission: (permission: Permission) => boolean
  isAdmin: boolean
}

const AuthContext = createContext<AuthState | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    checkAuth()
  }, [])

  useEffect(() => {
    const handleLogout = () => setUser(null)
    window.addEventListener('auth:logout', handleLogout)
    return () => window.removeEventListener('auth:logout', handleLogout)
  }, [])

  async function checkAuth() {
    try {
      const currentUser = await authApi.getCurrentUser()
      setUser(currentUser)
    } catch {
      setUser(null)
    } finally {
      setIsLoading(false)
    }
  }

  const login = useCallback(async (email: string, password: string) => {
    await authApi.login({ email, password })
    const currentUser = await authApi.getCurrentUser()
    setUser(currentUser)
  }, [])

  const register = useCallback(async (email: string, password: string, fullName?: string) => {
    await authApi.register({ email, password, full_name: fullName })
  }, [])

  const logout = useCallback(async () => {
    await authApi.logout()
    setUser(null)
  }, [])

  const hasPermission = useCallback(
    (permission: Permission): boolean => {
      if (!user) return false
      if (user.is_superuser) return true
      const permissions = ROLE_PERMISSIONS[user.role as Role] || []
      return permissions.includes(permission)
    },
    [user]
  )

  const isAdmin = user?.role === 'administrador' || user?.is_superuser === true

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: !!user,
        login,
        register,
        logout,
        hasPermission,
        isAdmin,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
