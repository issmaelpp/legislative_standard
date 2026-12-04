import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Post } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { ROLE_OPTIONS, CONTACT_TYPE_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function PostDetail() {
  const { id } = useParams<{ id: string }>()
  const [post, setPost] = useState<Post | null>(null)
  const { loading, markLoaded } = useRequestLoading(id ?? null)

  useEffect(() => {
    if (!id) return
    api
      .get<Post>(`/posts/${id}`)
      .then((res) => setPost(res.data))
      .catch(() => setPost(null))
      .finally(markLoaded)
  }, [id, markLoaded])

  if (loading) return <LoadingSpinner />

  if (!post) {
    return (
      <div className="space-y-4">
        <Link to="/cargos" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Cargos</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Cargo no encontrado</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to="/cargos" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Cargos</Link>

      <div>
        <h1 className="text-2xl font-bold text-gray-900">{post.label}</h1>
        {post.other_label && (
          <p className="mt-1 text-sm text-gray-500">Tambien conocido como: {post.other_label}</p>
        )}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Informacion</h2>
          <dl className="mt-3 space-y-3">
            {post.role && <Detail label="Rol" value={enumLabel(ROLE_OPTIONS, post.role)} />}
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Organizacion</dt>
              <dd className="mt-0.5 text-sm text-gray-900">
                <ResolvedName entityType="organizations" id={post.organization_id} />
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Area</dt>
              <dd className="mt-0.5 text-sm text-gray-900">
                <ResolvedName entityType="areas" id={post.area_id} fallback="N/A" />
              </dd>
            </div>
            {post.start_date && <Detail label="Fecha de Creacion" value={post.start_date} />}
            {post.end_date && <Detail label="Fecha de Eliminacion" value={post.end_date} />}
          </dl>
        </div>

        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Contacto</h2>
          {post.contact_details && post.contact_details.length > 0 ? (
            <ul className="mt-3 space-y-2">
              {post.contact_details.map((c: Record<string, unknown>, i: number) => (
                <li key={i} className="text-sm text-gray-600">
                  {enumLabel(CONTACT_TYPE_OPTIONS, c.type as string)}: {c.value as string}
                  {c.label ? ` (${c.label})` : ''}
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-sm text-gray-500">Sin datos de contacto</p>
          )}
        </div>
      </div>
    </div>
  )
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-xs font-medium uppercase text-gray-400">{label}</dt>
      <dd className="mt-0.5 text-sm text-gray-900">{value}</dd>
    </div>
  )
}
