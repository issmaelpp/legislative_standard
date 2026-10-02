export type Role = 'administrador' | 'legislador' | 'editor' | 'ciudadano'

export type Permission = 'create' | 'read' | 'update' | 'delete' | 'manage_users'

export type OAuthProvider = 'local' | 'google' | 'facebook' | 'instagram'

export interface User {
  id: string
  email: string
  full_name: string | null
  is_active: boolean
  is_superuser: boolean
  role: Role
  oauth_provider: OAuthProvider
}

export interface UserCreate {
  email: string
  password: string
  full_name?: string | null
}

export interface UserUpdate {
  email?: string | null
  full_name?: string | null
  password?: string | null
  is_active?: boolean | null
  role?: Role | null
}

export interface LoginRequest {
  email: string
  password: string
}

export interface TokenPair {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface AccessToken {
  access_token: string
  token_type: string
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface RegisterRequest {
  email: string
  password: string
  full_name?: string
}

export const ROLE_PERMISSIONS: Record<Role, Permission[]> = {
  administrador: ['create', 'read', 'update', 'delete', 'manage_users'],
  legislador: ['create', 'read', 'update'],
  editor: ['create', 'read', 'update'],
  ciudadano: ['read'],
}
