import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { VoteEvent } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import { RESULT_OPTIONS, VOTE_EVENT_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const CLASSIFICATION_OPTIONS = [
  { value: '', label: 'Todas las clases' },
  ...VOTE_EVENT_CLASSIFICATION_OPTIONS,
]

export default function VoteEventList() {
  const [events, setEvents] = useState<VoteEvent[]>([])
  const [classification, setClassification] = useState('')
  const [result, setResult] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([classification, result]))

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (classification) params.classification = classification
    if (result) params.result = result

    api
      .get<{ items?: VoteEvent[] } | VoteEvent[]>('/vote-events/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setEvents(res.data)
        else if (res.data.items) setEvents(res.data.items)
      })
      .catch(() => setEvents([]))
      .finally(markLoaded)
  }, [classification, result, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Votaciones</h1>
        <div className="flex gap-3">
          <select
            value={classification}
            onChange={(e) => setClassification(e.target.value)}
            className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
          >
            {CLASSIFICATION_OPTIONS.map((opt) => (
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
      ) : events.length === 0 ? (
        <EmptyState title="No se encontraron votaciones" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">ID</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Fecha</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Resultado</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Accion</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {events.map((event) => (
                <tr key={event.id} className="transition-colors hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{event.id}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                    {event.start_date || '-'}
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                      event.result === 'pass' ? 'bg-green-100 text-green-700' :
                      event.result === 'fail' ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-600'
                    }`}>
                      {enumLabel(RESULT_OPTIONS, event.result, 'Pendiente')}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right text-sm">
                    <Link to={`/votaciones/${event.id}`} className="font-medium text-gray-900 hover:underline">
                      Ver detalle
                    </Link>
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
