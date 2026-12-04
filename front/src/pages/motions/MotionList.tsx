import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Motion } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import { MOTION_CLASSIFICATION_OPTIONS, RESULT_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const CLASSIFICATION_FILTER_OPTIONS = [
  { value: '', label: 'Todos los tipos' },
  ...MOTION_CLASSIFICATION_OPTIONS,
]

export default function MotionList() {
  const [motions, setMotions] = useState<Motion[]>([])
  const [classification, setClassification] = useState('')
  const [result, setResult] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([classification, result]))

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (classification) params.classification = classification
    if (result) params.result = result

    api
      .get<{ items?: Motion[] } | Motion[]>('/motions/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setMotions(res.data)
        else if (res.data.items) setMotions(res.data.items)
      })
      .catch(() => setMotions([]))
      .finally(markLoaded)
  }, [classification, result, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Mociones</h1>
        <div className="flex gap-3">
          <select
            value={classification}
            onChange={(e) => setClassification(e.target.value)}
            className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
          >
            {CLASSIFICATION_FILTER_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
          <select
            value={result}
            onChange={(e) => setResult(e.target.value)}
            className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
          >
            <option value="">Todos los resultados</option>
            <option value="pass">Aprobada</option>
            <option value="fail">Rechazada</option>
          </select>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : motions.length === 0 ? (
        <EmptyState title="No se encontraron mociones" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Texto</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Tipo</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Creador</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Resultado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {motions.map((motion) => (
                <tr key={motion.id} className="transition-colors hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm">
                    <Link to={`/mociones/${motion.slug || motion.id}`} className="font-medium text-gray-900 hover:underline">
                      {motion.text.length > 80 ? motion.text.substring(0, 80) + '...' : motion.text}
                    </Link>
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                    {enumLabel(MOTION_CLASSIFICATION_OPTIONS, motion.classification)}
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">
                    <ResolvedName entityType="people" id={motion.creator_id} fallback="-" />
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                      motion.result === 'pass' ? 'bg-green-100 text-green-700' :
                      motion.result === 'fail' ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-600'
                    }`}>
                      {enumLabel(RESULT_OPTIONS, motion.result, 'Pendiente')}
                    </span>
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
