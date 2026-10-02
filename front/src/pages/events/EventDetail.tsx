import { useParams, Link } from 'react-router-dom'
import type { Event } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { EVENT_CLASSIFICATION_OPTIONS, EVENT_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import { useSlug } from '@/hooks/useSlug'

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

export default function EventDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: event, loading, error } = useSlug<Event>('events', id)

  if (loading) return <LoadingSpinner />

  if (error || !event) {
    return (
      <div className="space-y-4">
        <Link to="/eventos" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Eventos</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Evento no encontrado</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to="/eventos" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Eventos</Link>

      <div>
        {event.status && (
          <span className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ${getEventStatusBadge(event.status)}`}>
            {enumLabel(EVENT_STATUS_OPTIONS, event.status)}
          </span>
        )}
        <h1 className="mt-2 text-2xl font-bold text-gray-900">{event.name}</h1>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Informacion</h2>
          <dl className="mt-3 space-y-3">
            {event.description && (
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Descripcion</dt>
                <dd className="mt-0.5 text-sm text-gray-900">{event.description}</dd>
              </div>
            )}
            {event.classification && <Detail label="Clasificacion" value={enumLabel(EVENT_CLASSIFICATION_OPTIONS, event.classification)} />}
            {event.start_date && <Detail label="Inicio" value={event.start_date} />}
            {event.end_date && <Detail label="Fin" value={event.end_date} />}
            {event.location && <Detail label="Ubicacion" value={event.location} />}
          </dl>
        </div>

        <div className="space-y-4">
          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Relaciones</h2>
            <dl className="mt-3 space-y-3">
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Organizacion</dt>
                <dd className="mt-0.5 text-sm text-gray-900">
                  <ResolvedName entityType="organizations" id={event.organization_id} fallback="-" />
                </dd>
              </div>
              {event.parent_id && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Evento Padre</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">
                    <ResolvedName entityType="events" id={event.parent_id} />
                  </dd>
                </div>
              )}
            </dl>
          </div>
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
