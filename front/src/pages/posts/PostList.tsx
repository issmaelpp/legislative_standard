import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Post } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import { ROLE_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function PostList() {
  const [posts, setPosts] = useState<Post[]>([])
  const [organizationId, setOrganizationId] = useState('')
  const { loading, markLoaded } = useRequestLoading(organizationId)

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (organizationId) params.organization_id = organizationId

    api
      .get<{ items?: Post[] } | Post[]>('/posts/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setPosts(res.data)
        else if (res.data.items) setPosts(res.data.items)
      })
      .catch(() => setPosts([]))
      .finally(markLoaded)
  }, [organizationId, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Cargos</h1>
        <input
          type="text"
          placeholder="Filtrar por Org. ID..."
          value={organizationId}
          onChange={(e) => setOrganizationId(e.target.value)}
          className="w-64 rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
        />
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : posts.length === 0 ? (
        <EmptyState title="No se encontraron cargos" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Cargo</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Rol</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Organizacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Area</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {posts.map((post) => (
                <tr key={post.id} className="transition-colors hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm">
                    <Link to={`/cargos/${post.id}`} className="font-medium text-gray-900 hover:underline">
                      {post.label}
                    </Link>
                    {post.other_label && (
                      <span className="ml-2 text-xs text-gray-400">({post.other_label})</span>
                    )}
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                    {enumLabel(ROLE_OPTIONS, post.role)}
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">
                    <ResolvedName entityType="organizations" id={post.organization_id} />
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                    <ResolvedName entityType="areas" id={post.area_id} fallback="-" />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
