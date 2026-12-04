import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Area } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import { AREA_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function AreaList() {
  const [areas, setAreas] = useState<Area[]>([])
  const [classification, setClassification] = useState('')
  const { loading, markLoaded } = useRequestLoading(classification)

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (classification) params.classification = classification

    api
      .get<{ items?: Area[] } | Area[]>('/areas/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setAreas(res.data)
        else if (res.data.items) setAreas(res.data.items)
      })
      .catch(() => setAreas([]))
      .finally(markLoaded)
  }, [classification, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Areas Geograficas</h1>
        <select
          value={classification}
          onChange={(e) => setClassification(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
        >
          <option value="">Todas</option>
          {AREA_CLASSIFICATION_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : areas.length === 0 ? (
        <EmptyState title="No se encontraron areas" />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {areas.map((area) => (
            <Link
              key={area.id}
              to={`/areas/${area.id}`}
              className="rounded-lg border border-gray-200 bg-white p-5 transition-shadow hover:shadow-md"
            >
              <span className="inline-block rounded-full bg-gray-100 px-2 py-0.5 text-xs font-medium text-gray-600">
                {enumLabel(AREA_CLASSIFICATION_OPTIONS, area.classification, 'Sin clasificar')}
              </span>
              <h3 className="mt-2 text-lg font-semibold text-gray-900">{area.name}</h3>
              {area.identifier && (
                <p className="mt-1 text-sm text-gray-500">{area.identifier}</p>
              )}
              {area.parent_id && (
                <p className="mt-1 text-xs text-gray-400">
                  En: <ResolvedName entityType="areas" id={area.parent_id} />
                </p>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
