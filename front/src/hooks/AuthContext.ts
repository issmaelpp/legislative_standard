import { createContext } from 'react'
import type { User, Permission } from '@/types'

export interface AuthState {
  user: User | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName?: string) => Promise<void>
  logout: () => Promise<void>
  hasPermission: (permission: Permission) => boolean
  isAdmin: boolean
}

export const AuthContext = createContext<AuthState | undefined>(undefined)
