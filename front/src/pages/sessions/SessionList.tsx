import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import { formatDate } from '@/lib/utils'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import { EVENT_CLASSIFICATION_OPTIONS, EVENT_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import type { Event } from '@/types'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function getClassificationBadge(classification: string | null | undefined) {
  const map: Record<string, string> = {
    ordinary_session: 'bg-green-100 text-green-700',
    extraordinary_session: 'bg-blue-100 text-blue-700',
    preparatory_session: 'bg-gray-100 text-gray-700',
    special_session: 'bg-purple-100 text-purple-700',
    public_session: 'bg-teal-100 text-teal-700',
    secret_session: 'bg-red-100 text-red-700',
    committee_of_the_whole: 'bg-indigo-100 text-indigo-700',
    interpellation: 'bg-orange-100 text-orange-700',
  }
  return map[classification || ''] || 'bg-gray-100 text-gray-600'
}

function getStatusBadge(status: string | null | undefined) {
  const map: Record<string, string> = {
    scheduled: 'bg-blue-100 text-blue-700',
    in_progress: 'bg-yellow-100 text-yellow-700',
    finished: 'bg-green-100 text-green-700',
    cancelled: 'bg-red-100 text-red-700',
    suspended: 'bg-orange-100 text-orange-700',
    no_quorum: 'bg-gray-100 text-gray-700',
  }
  return map[status || ''] || 'bg-gray-100 text-gray-600'
}

export default function SessionList() {
  const [sessions, setSessions] = useState<Event[]>([])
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
        const data = Array.isArray(res.data)
          ? res.data
          : res.data.items || []
        setSessions(
          [...data].sort(
            (a, b) =>
              new Date(b.start_date || '').getTime() -
              new Date(a.start_date || '').getTime()
          )
        )
      })
      .catch(() => setSessions([]))
      .finally(markLoaded)
  }, [classification, status, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Sesiones</h1>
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
      ) : sessions.length === 0 ? (
        <EmptyState title="No se encontraron sesiones" />
      ) : (
        <div className="space-y-4">
          {sessions.map((session) => (
            <div
              key={session.id}
              className="rounded-lg border border-gray-200 bg-white p-6 transition-shadow hover:shadow-md"
            >
              <div className="flex flex-wrap items-center gap-2 mb-3">
                <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${getClassificationBadge(session.classification)}`}>
                  {enumLabel(EVENT_CLASSIFICATION_OPTIONS, session.classification)}
                </span>
                <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${getStatusBadge(session.status)}`}>
                  {enumLabel(EVENT_STATUS_OPTIONS, session.status)}
                </span>
              </div>
              <h2 className="text-lg font-semibold text-gray-900">
                <Link to={`/sesiones/${session.slug || session.id}`} className="hover:underline">
                  {session.name}
                </Link>
              </h2>
              <p className="mt-1 text-sm text-gray-500">{formatDate(session.start_date)}</p>
              {session.description && (
                <p className="mt-2 text-sm text-gray-600">
                  {session.description.length > 150
                    ? session.description.substring(0, 150) + '...'
                    : session.description}
                </p>
              )}
              <div className="mt-3 flex flex-wrap items-center gap-4 text-sm">
                <span className={`inline-flex items-center gap-1 font-medium ${session.quorum_achieved == null ? 'text-gray-500' : session.quorum_achieved ? 'text-green-600' : 'text-red-600'}`}>
                  Quórum: {session.quorum_achieved == null ? 'No informado' : session.quorum_achieved ? 'Sí' : 'No'}
                </span>
                {session.members_present_at_opening != null && (
                  <span className="text-gray-500">{session.members_present_at_opening} miembros presentes</span>
                )}
                {session.links?.filter((link) => link.note === 'Noticia oficial de la sesión' && typeof link.url === 'string' && link.url.startsWith('https://')).map((link) => (
                  <a key={link.url as string} href={link.url as string} target="_blank" rel="noopener noreferrer" className="font-medium text-blue-700 hover:underline">
                    Leer noticia oficial ↗
                  </a>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
