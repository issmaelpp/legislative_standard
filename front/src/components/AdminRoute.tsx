import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '@/hooks'
import LoadingSpinner from '@/components/shared/LoadingSpinner'

export default function AdminRoute() {
  const { isAdmin, isLoading } = useAuth()

  if (isLoading) return <LoadingSpinner />
  if (!isAdmin) return <Navigate to="/" replace />

  return <Outlet />
}
