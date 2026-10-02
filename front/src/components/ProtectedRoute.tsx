import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '@/hooks'
import LoadingSpinner from '@/components/shared/LoadingSpinner'

export default function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) return <LoadingSpinner />
  if (!isAuthenticated) return <Navigate to="/ingresar" replace />

  return <Outlet />
}
