import { useAuth } from './useAuthContext'
import type { Permission } from '@/types'

export function usePermission() {
  const { hasPermission, isAdmin, isAuthenticated, user } = useAuth()

  return {
    can: (permission: Permission) => hasPermission(permission),
    canCreate: hasPermission('create'),
    canRead: hasPermission('read'),
    canUpdate: hasPermission('update'),
    canDelete: hasPermission('delete'),
    canManageUsers: hasPermission('manage_users'),
    isAdmin,
    isAuthenticated,
    user,
  }
}
