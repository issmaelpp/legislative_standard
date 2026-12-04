import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Event } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import { EVENT_CLASSIFICATION_OPTIONS, EVENT_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function getEventStatusBadge(status: string | null | undefined) {
  switch (status) {
    case 'scheduled':
    case 'finished':
      return 'bg-green-100 text-green-700'
    case 'cancelled':
    case 'no_quorum':
      return 'bg-red-100 text-red-700'
    case 'in_progress':
      return 'bg-blue-100 text-blue-700'
    case 'suspended':
      return 'bg-yellow-100 text-yellow-700'
    default:
      return 'bg-gray-100 text-gray-600'
  }
}

export default function EventList() {
  const [events, setEvents] = useState<Event[]>([])
  const [classification, setClassification] = useState('')
  const [status, setStatus] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([classification, status]))

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (classification) params.classification = classification
    if (status) params.status = status

    api
      .get<{ items?: Event[] } | Event[]>('/events/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setEvents(res.data)
        else if (res.data.items) setEvents(res.data.items)
      })
      .catch(() => setEvents([]))
      .finally(markLoaded)
  }, [classification, status, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Eventos</h1>
        <div className="flex gap-3">
          <select
            value={classification}
            onChange={(e) => setClassification(e.target.value)}
            className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
          >
            <option value="">Todas las clases</option>
            {EVENT_CLASSIFICATION_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
          >
            <option value="">Todos los estados</option>
            {EVENT_STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : events.length === 0 ? (
        <EmptyState title="No se encontraron eventos" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Nombre</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Clase</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Estado</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Organizacion</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {events.map((event) => (
                <tr key={event.id} className="transition-colors hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm">
                    <Link to={`/eventos/${event.slug || event.id}`} className="font-medium text-gray-900 hover:underline">
                      {event.name}
                    </Link>
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                    {enumLabel(EVENT_CLASSIFICATION_OPTIONS, event.classification)}
                  </td>
                  <td className="hidden px-6 py-4 text-sm sm:table-cell">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${getEventStatusBadge(event.status)}`}>
                      {enumLabel(EVENT_STATUS_OPTIONS, event.status)}
                    </span>
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">
                    <ResolvedName entityType="organizations" id={event.organization_id} fallback="-" />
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
