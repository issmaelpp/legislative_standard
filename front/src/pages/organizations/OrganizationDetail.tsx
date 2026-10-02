import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Organization, Membership } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { ORG_CLASSIFICATION_OPTIONS, ROLE_OPTIONS, enumLabel } from '@/lib/options'
import { useSlug } from '@/hooks/useSlug'

export default function OrganizationDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: org, loading, error } = useSlug<Organization>('organizations', id)
  const [memberships, setMemberships] = useState<Membership[]>([])

  useEffect(() => {
    if (!org?.id) return
    api
      .get<{ items?: Membership[] } | Membership[]>('/memberships/', { params: { organization_id: org.id } })
      .then((res) => {
        if (Array.isArray(res.data)) setMemberships(res.data)
        else if (res.data.items) setMemberships(res.data.items)
      })
      .catch(() => {})
  }, [org?.id])

  if (loading) return <LoadingSpinner />

  if (error || !org) {
    return (
      <div className="space-y-4">
        <Link to="/organizaciones" className="text-sm text-gray-500">&larr; Volver</Link>
        <p className="text-gray-500">Organizacion no encontrada</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to="/organizaciones" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Organizaciones</Link>

      <div>
        <span className="inline-block rounded-full bg-gray-100 px-3 py-1 text-sm font-medium text-gray-700">
          {enumLabel(ORG_CLASSIFICATION_OPTIONS, org.classification, 'Sin clasificar')}
        </span>
        <h1 className="mt-2 text-2xl font-bold text-gray-900">{org.name}</h1>
        {org.abstract && <p className="mt-1 text-sm text-gray-500">{org.abstract}</p>}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Informacion</h2>
          <dl className="mt-3 space-y-2">
            {org.founding_date && <Detail label="Fundacion" value={org.founding_date} />}
            {org.dissolution_date && <Detail label="Disolucion" value={org.dissolution_date} />}
            {org.parent_id && (
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Organizacion Padre</dt>
                <dd className="mt-0.5 text-sm text-gray-900">
                  <ResolvedName entityType="organizations" id={org.parent_id} />
                </dd>
              </div>
            )}
            {org.description && (
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Descripcion</dt>
                <dd className="mt-0.5 text-sm text-gray-900">{org.description}</dd>
              </div>
            )}
          </dl>
        </div>

        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Miembros</h2>
          {memberships.length === 0 ? (
            <p className="mt-2 text-sm text-gray-500">Sin miembros registrados</p>
          ) : (
            <ul className="mt-3 space-y-2">
              {memberships.map((m) => (
                <li key={m.id} className="flex items-center justify-between rounded-md bg-gray-50 px-3 py-2">
                  <span className="text-sm text-gray-600">
                    <ResolvedName entityType="people" id={m.person_id} />
                    {m.role ? <span className="text-gray-400"> — {enumLabel(ROLE_OPTIONS, m.role)}</span> : ''}
                  </span>
                  {m.start_date && (
                    <span className="text-xs text-gray-400">
                      {m.start_date}{m.end_date ? ` → ${m.end_date}` : ''}
                    </span>
                  )}
                </li>
              ))}
            </ul>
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
      <dd className="text-sm text-gray-900">{value}</dd>
    </div>
  )
}
