import api from './api'
import type { LoginRequest, RegisterRequest, User } from '@/types'

export async function login(credentials: LoginRequest): Promise<void> {
  await api.post('/auth/login', credentials)
}

export async function register(data: RegisterRequest): Promise<User> {
  const response = await api.post<User>('/auth/register', data)
  return response.data
}

export async function refreshToken(): Promise<void> {
  await api.post('/auth/refresh')
}

export async function getCurrentUser(): Promise<User> {
  const { data } = await api.get<User>('/auth/me')
  return data
}

export async function logout(): Promise<void> {
  await api.post('/auth/logout', {})
  window.dispatchEvent(new CustomEvent('auth:logout'))
}
