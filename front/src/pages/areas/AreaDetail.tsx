import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Area } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { AREA_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function AreaDetail() {
  const { id } = useParams<{ id: string }>()
  const [area, setArea] = useState<Area | null>(null)
  const { loading, markLoaded } = useRequestLoading(id ?? null)

  useEffect(() => {
    if (!id) return
    api
      .get<Area>(`/areas/${id}`)
      .then((res) => setArea(res.data))
      .catch(() => setArea(null))
      .finally(markLoaded)
  }, [id, markLoaded])

  if (loading) return <LoadingSpinner />

  if (!area) {
    return (
      <div className="space-y-4">
        <Link to="/areas" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Areas</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Area no encontrada</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to="/areas" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Areas</Link>

      <div>
        <span className="inline-block rounded-full bg-gray-100 px-3 py-1 text-sm font-medium text-gray-700">
          {enumLabel(AREA_CLASSIFICATION_OPTIONS, area.classification, 'Sin clasificar')}
        </span>
        <h1 className="mt-2 text-2xl font-bold text-gray-900">{area.name}</h1>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Informacion</h2>
          <dl className="mt-3 space-y-3">
            {area.identifier && <Detail label="Identificador" value={area.identifier} />}
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Area Padre</dt>
              <dd className="mt-0.5 text-sm text-gray-900">
                <ResolvedName entityType="areas" id={area.parent_id} fallback="Ninguna (raiz)" />
              </dd>
            </div>
          </dl>
        </div>

        {area.geometry && (
          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Geometria</h2>
            <pre className="mt-3 overflow-auto rounded-md bg-gray-50 p-3 text-xs text-gray-600">
              {JSON.stringify(area.geometry, null, 2)}
            </pre>
          </div>
        )}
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
