import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Organization } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import { ORG_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const CLASSIFICATION_OPTIONS = [
  { value: '', label: 'Todas' },
  ...ORG_CLASSIFICATION_OPTIONS,
]

export default function OrganizationList() {
  const [orgs, setOrgs] = useState<Organization[]>([])
  const [classification, setClassification] = useState('')
  const { loading, markLoaded } = useRequestLoading(classification)

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (classification) params.classification = classification

    api
      .get<{ items?: Organization[] } | Organization[]>('/organizations/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setOrgs(res.data)
        else if (res.data.items) setOrgs(res.data.items)
      })
      .catch(() => setOrgs([]))
      .finally(markLoaded)
  }, [classification, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Organizaciones</h1>
        <select
          value={classification}
          onChange={(e) => setClassification(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
        >
          {CLASSIFICATION_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : orgs.length === 0 ? (
        <EmptyState title="No se encontraron organizaciones" />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {orgs.map((org) => (
            <Link
              key={org.id}
              to={`/organizaciones/${org.slug || org.id}`}
              className="rounded-lg border border-gray-200 bg-white p-5 transition-shadow hover:shadow-md"
            >
              <span className="inline-block rounded-full bg-gray-100 px-2 py-0.5 text-xs font-medium text-gray-600">
                {enumLabel(ORG_CLASSIFICATION_OPTIONS, org.classification, 'Sin clasificar')}
              </span>
              <h3 className="mt-2 text-lg font-semibold text-gray-900">{org.name}</h3>
              {org.founding_date && (
                <p className="mt-1 text-sm text-gray-500">Desde {org.founding_date}</p>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
