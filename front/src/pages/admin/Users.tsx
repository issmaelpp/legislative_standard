import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { User } from '@/types'
import { getRoleBadge } from '@/lib/utils'
import LoadingSpinner from '@/components/shared/LoadingSpinner'

const ROLES = ['administrador', 'legislador', 'editor', 'ciudadano'] as const

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [updating, setUpdating] = useState<string | null>(null)

  useEffect(() => {
    loadUsers()
  }, [])

  async function loadUsers() {
    setLoading(true)
    try {
      const res = await api.get<User[]>('/users/', { params: { limit: 100 } })
      setUsers(Array.isArray(res.data) ? res.data : [])
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al cargar usuarios')
    }
    finally { setLoading(false) }
  }

  async function updateRole(userId: string, role: string) {
    setUpdating(userId)
    try {
      await api.put(`/users/${userId}`, { role })
      setUsers((prev) => prev.map((u) => (u.id === userId ? { ...u, role: role as User['role'] } : u)))
    } catch (err: any) { toast.error(err.userMessage || 'Error al actualizar rol') }
    finally { setUpdating(null) }
  }

  async function toggleActive(userId: string, isActive: boolean) {
    setUpdating(userId)
    try {
      if (isActive) {
        await api.post(`/users/${userId}/deactivate`)
      } else {
        await api.put(`/users/${userId}`, { is_active: true })
      }
      setUsers((prev) => prev.map((u) => (u.id === userId ? { ...u, is_active: !isActive } : u)))
    } catch (err: any) { toast.error(err.userMessage || 'Error al cambiar estado') }
    finally { setUpdating(null) }
  }

  async function deleteUser(userId: string) {
    if (!confirm('Estas seguro de eliminar este usuario?')) return
    setUpdating(userId)
    try {
      await api.delete(`/users/${userId}`)
      setUsers((prev) => prev.filter((u) => u.id !== userId))
    } catch (err: any) { toast.error(err.userMessage || 'Error al eliminar usuario') }
    finally { setUpdating(null) }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Gestion de Usuarios</h1>

      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
        <table className="w-full">
          <thead className="border-b border-gray-200 bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase text-gray-500">Email</th>
              <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Nombre</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase text-gray-500">Rol</th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase text-gray-500">Estado</th>
              <th className="px-6 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {users.map((u) => (
              <tr key={u.id}>
                <td className="px-6 py-4 text-sm text-gray-900">{u.email}</td>
                <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">{u.full_name || '-'}</td>
                <td className="px-6 py-4 text-sm">
                  <select
                    value={u.role}
                    onChange={(e) => updateRole(u.id, e.target.value)}
                    disabled={updating === u.id}
                    className="rounded border border-gray-200 px-2 py-1 text-xs"
                  >
                    {ROLES.map((r) => (
                      <option key={r} value={r}>{getRoleBadge(r).label}</option>
                    ))}
                  </select>
                </td>
                <td className="px-6 py-4">
                  <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                    u.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                  }`}>
                    {u.is_active ? 'Activo' : 'Inactivo'}
                  </span>
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex justify-end gap-2">
                    <button
                      onClick={() => toggleActive(u.id, u.is_active)}
                      disabled={updating === u.id}
                      className="text-xs font-medium text-gray-600 hover:text-gray-900"
                    >
                      {u.is_active ? 'Desactivar' : 'Activar'}
                    </button>
                    <button
                      onClick={() => deleteUser(u.id)}
                      disabled={updating === u.id}
                      className="text-xs font-medium text-red-600 hover:text-red-800"
                    >
                      Eliminar
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
