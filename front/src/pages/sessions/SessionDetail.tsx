import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useRequestLoading } from '@/hooks/useRequestLoading'
import api from '@/lib/api'
import { formatDate } from '@/lib/utils'
import ResolvedName from '@/components/shared/ResolvedName'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import SessionOrderTable, { type SessionOrderItem } from '@/components/shared/SessionOrderTable'
import {
  EVENT_CLASSIFICATION_OPTIONS,
  EVENT_STATUS_OPTIONS,
  VOTE_OPTION_OPTIONS,
  VOTE_EVENT_CLASSIFICATION_OPTIONS,
  RESULT_OPTIONS,
  AGENDA_ITEM_CLASSIFICATION_OPTIONS,
  ATTENDANCE_STATUS_OPTIONS,
  MINUTES_APPROVAL_STATUS_OPTIONS,
  SPEECH_TYPE_OPTIONS,
  enumLabel,
} from '@/lib/options'
import type { Event, AgendaItem, AttendanceRecord, VoteEvent, Minutes, Speech } from '@/types'
import { useSlug } from '@/hooks/useSlug'

const TABS = [
  { key: 'info', label: 'Informacion' },
  { key: 'session-order', label: 'Orden de sesión' },
  { key: 'agenda', label: 'Orden del Dia' },
  { key: 'attendance', label: 'Asistencia' },
  { key: 'votes', label: 'Votaciones' },
  { key: 'minutes', label: 'Acta' },
  { key: 'speeches', label: 'Discursos' },
] as const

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

function getAttendanceStatusBadge(status: string) {
  const map: Record<string, string> = {
    present: 'bg-green-100 text-green-700',
    absent_with_notice: 'bg-yellow-100 text-yellow-700',
    absent_without_notice: 'bg-red-100 text-red-700',
    absent_with_permission: 'bg-blue-100 text-blue-700',
  }
  return map[status] || 'bg-gray-100 text-gray-600'
}

function extractItems<T>(res: { data: { items?: T[] } | T[] }): T[] {
  if (Array.isArray(res.data)) return res.data as T[]
  return (res.data as { items?: T[] }).items || []
}

function toEmbedUrl(url: string): string {
  if (url.includes('youtube.com/watch?v=')) {
    const videoId = url.split('v=')[1]?.split('&')[0]
    if (videoId) return `https://www.youtube.com/embed/${videoId}`
  }
  if (url.includes('youtu.be/')) {
    const videoId = url.split('youtu.be/')[1]?.split('?')[0]
    if (videoId) return `https://www.youtube.com/embed/${videoId}`
  }
  return url
}

export default function SessionDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: event, loading, error } = useSlug<Event>('events', id)
  const [tab, setTab] = useState<string>('info')

  const [agendaItems, setAgendaItems] = useState<AgendaItem[]>([])
  const [orderItems, setOrderItems] = useState<SessionOrderItem[]>([])
  const [ordersError, setOrdersError] = useState(false)
  const [attendance, setAttendance] = useState<AttendanceRecord[]>([])
  const [votes, setVotes] = useState<VoteEvent[]>([])
  const [minutesList, setMinutesList] = useState<Minutes[]>([])
  const [speeches, setSpeeches] = useState<Speech[]>([])
  const { loading: loadingRelated, markLoaded } = useRequestLoading(event?.id ?? null)

  useEffect(() => {
    if (!event?.id) return
    Promise.allSettled([
      api.get('/agenda-items/', { params: { event_id: event.id } }),
      api.get('/attendance/', { params: { event_id: event.id } }),
      api.get('/vote-events/', { params: { legislative_session_id: event.id } }),
      api.get('/minutes/', { params: { event_id: event.id } }),
      api.get('/speeches/', { params: { event_id: event.id } }),
      api.get(`/events/${event.id}/order-items`),
    ])
      .then(([agRes, attRes, voteRes, minRes, speechRes, ordersRes]) => {
        setOrderItems(ordersRes.status === 'fulfilled' ? extractItems<SessionOrderItem>(ordersRes.value) : [])
        setOrdersError(ordersRes.status === 'rejected')
        setAgendaItems(agRes.status === 'fulfilled' ? [...extractItems<AgendaItem>(agRes.value)].sort((a, b) => a.order - b.order) : [])
        setAttendance(attRes.status === 'fulfilled' ? extractItems<AttendanceRecord>(attRes.value) : [])
        setVotes(voteRes.status === 'fulfilled' ? extractItems<VoteEvent>(voteRes.value) : [])
        setMinutesList(minRes.status === 'fulfilled' ? extractItems<Minutes>(minRes.value) : [])
        setSpeeches(speechRes.status === 'fulfilled' ? extractItems<Speech>(speechRes.value) : [])
      })
      .catch(() => {})
      .finally(markLoaded)
  }, [event?.id, markLoaded])

  if (loading) return <LoadingSpinner />

  if (error || !event) {
    return (
      <div className="space-y-4">
        <Link to="/sesiones" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Sesiones</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Sesion no encontrada</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to="/sesiones" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Sesiones</Link>

      <div>
        <div className="flex flex-wrap items-center gap-2 mb-2">
          <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${getClassificationBadge(event.classification)}`}>
            {enumLabel(EVENT_CLASSIFICATION_OPTIONS, event.classification)}
          </span>
          <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${getStatusBadge(event.status)}`}>
            {enumLabel(EVENT_STATUS_OPTIONS, event.status)}
          </span>
        </div>
        <h1 className="text-2xl font-bold text-gray-900">{event.name}</h1>
        <div className="mt-2 flex flex-wrap gap-x-6 gap-y-1 text-sm text-gray-500">
          <span>{formatDate(event.start_date)}</span>
          {event.location && <span>{event.location}</span>}
        </div>
        {event.status === 'in_progress' && event.stream_url && (
          <span className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-red-100 px-3 py-1 text-xs font-bold text-red-700 animate-pulse">
            <span className="h-2 w-2 rounded-full bg-red-500" /> EN VIVO
          </span>
        )}
        {event.description && (
          <p className="mt-3 text-sm text-gray-700">{event.description.split('\n')[0]}</p>
        )}
      </div>

      {event.sources?.some((source) => source.kind === 'session_orders_2026' && source.date_discrepancy) && (
        <p className="rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900">
          La fecha de esta ficha se actualizó según el archivo de órdenes; difiere de la fecha registrada anteriormente en la noticia.
        </p>
      )}

      <div className="border-b border-gray-200">
        <nav className="flex gap-1 -mb-px overflow-x-auto" role="tablist">
          {TABS.map((t) => (
            <button
              key={t.key}
              role="tab"
              aria-selected={tab === t.key}
              onClick={() => setTab(t.key)}
              className={`whitespace-nowrap px-4 py-2.5 text-sm font-medium border-b-2 transition-colors ${tab === t.key ? 'border-gray-900 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'}`}
            >
              {t.label}
            </button>
          ))}
        </nav>
      </div>

      <div>
        {loadingRelated ? (
          <LoadingSpinner />
        ) : (
          <>
            {tab === 'info' && (
              <InfoTab event={event} />
            )}
            {tab === 'agenda' && (
              event.sources?.some((source) => source.kind === 'session_orders_2026')
                ? ordersError ? <p role="alert">No se pudieron cargar los órdenes. Volvé a cargar la página.</p>
                  : <SessionOrderTable items={orderItems.filter((item) => item.order_kind === 'agenda')} title="Orden del día" />
                : <AgendaTab items={agendaItems} />
            )}
            {tab === 'session-order' && (
              event.sources?.some((source) => source.kind === 'session_orders_2026')
                ? ordersError ? <p role="alert">No se pudieron cargar los órdenes. Volvé a cargar la página.</p>
                  : <div className="space-y-6">
                      <SessionOrderTable items={orderItems.filter((item) => item.order_kind === 'session_order')} title="Orden de sesión" />
                      {orderItems.some((item) => item.order_kind === 'unclassified') && (
                        <div className="space-y-3">
                          <p className="text-sm text-amber-800">Estos bloques no tienen una sección identificable en el archivo. Se conservan aquí para revisión, sin asignarlos a ninguno de los dos órdenes.</p>
                          <SessionOrderTable items={orderItems.filter((item) => item.order_kind === 'unclassified')} title="Bloques sin sección identificada" />
                        </div>
                      )}
                    </div>
                : <div className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">No hay un orden de sesión cargado</div>
            )}
            {tab === 'attendance' && <AttendanceTab records={attendance} />}
            {tab === 'votes' && <VotesTab votes={votes} />}
            {tab === 'minutes' && <MinutesTab minutes={minutesList} />}
            {tab === 'speeches' && <SpeechesTab speeches={speeches} />}
          </>
        )}
      </div>
    </div>
  )
}

function InfoTab({ event }: { event: Event }) {
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <div className="rounded-lg border border-gray-200 bg-white p-5">
        <h3 className="text-sm font-semibold text-gray-900">Detalles de la Sesion</h3>
        <dl className="mt-3 space-y-3">
          {event.end_date && (
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Finalizo</dt>
              <dd className="mt-0.5 text-sm text-gray-900">{formatDate(event.end_date)}</dd>
            </div>
          )}
          {event.organization_id && (
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Organizado por</dt>
              <dd className="mt-0.5 text-sm text-gray-900">
                <ResolvedName entityType="organizations" id={event.organization_id} />
              </dd>
            </div>
          )}
        </dl>
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-5">
        <h3 className="text-sm font-semibold text-gray-900">Quorum y Asistencia</h3>
        <dl className="mt-3 space-y-3">
          <div>
            <dt className="text-xs font-medium uppercase text-gray-400">Quorum</dt>
            <dd className="mt-0.5">
              <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${event.quorum_achieved == null ? 'bg-gray-100 text-gray-600' : event.quorum_achieved ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                {event.quorum_achieved == null ? 'No informado' : event.quorum_achieved ? 'Alcanzado' : 'No alcanzado'}
              </span>
            </dd>
          </div>
          {event.members_present_at_opening != null && (
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Miembros presentes al inicio</dt>
              <dd className="mt-0.5 text-sm text-gray-900">{event.members_present_at_opening}</dd>
            </div>
          )}
        </dl>
      </div>

      {event.stream_url && (
        <div className="rounded-lg border border-gray-200 bg-white p-5 sm:col-span-2">
          <h3 className="text-sm font-semibold text-gray-900">
            Transmision en Vivo
            {event.status === 'in_progress' && (
              <span className="ml-2 inline-flex items-center gap-1 rounded-full bg-red-100 px-2 py-0.5 text-xs font-bold text-red-700 animate-pulse">
                <span className="h-1.5 w-1.5 rounded-full bg-red-500" /> EN VIVO
              </span>
            )}
          </h3>
          <div className="mt-3 overflow-hidden rounded-md bg-black">
            <iframe
              src={toEmbedUrl(event.stream_url)}
              className="aspect-video w-full"
              allow="autoplay; encrypted-media"
              allowFullScreen
              title="Transmision de la sesion"
            />
          </div>
        </div>
      )}

      {event.recording_url && (
        <div className="rounded-lg border border-gray-200 bg-white p-5 sm:col-span-2">
          <h3 className="text-sm font-semibold text-gray-900">Grabacion de la Sesion</h3>
          <div className="mt-3 overflow-hidden rounded-md bg-black">
            <iframe
              src={toEmbedUrl(event.recording_url)}
              className="aspect-video w-full"
              allow="autoplay; encrypted-media"
              allowFullScreen
              title="Grabacion de la sesion"
            />
          </div>
        </div>
      )}

      {event.description && (
        <div className="rounded-lg border border-gray-200 bg-white p-5 sm:col-span-2">
          <h3 className="text-sm font-semibold text-gray-900">{event.sources?.some((source) => source.kind === 'official_session_news') ? 'Información publicada sobre la sesión' : 'Descripción'}</h3>
          <p className="mt-3 text-sm text-gray-700 whitespace-pre-wrap">{event.description}</p>
          {event.links?.filter((link) => link.note === 'Noticia oficial de la sesión' && typeof link.url === 'string' && link.url.startsWith('https://')).map((link) => (
            <a key={link.url as string} href={link.url as string} target="_blank" rel="noopener noreferrer" className="mt-4 inline-flex text-sm font-medium text-blue-700 hover:underline">
              Leer la noticia completa en el sitio del Concejo ↗
            </a>
          ))}
        </div>
      )}
    </div>
  )
}

function AgendaTab({ items, emptyMessage = 'No hay puntos en el orden del dia' }: { items: AgendaItem[]; emptyMessage?: string }) {
  if (items.length === 0) {
    return <div className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">{emptyMessage}</div>
  }

  return (
    <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
      <table className="w-full">
        <thead className="border-b border-gray-200 bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">#</th>
            <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Clasificacion</th>
            <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Notas</th>
            <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Mocion</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {items.map((item) => (
            <tr key={item.id} className="transition-colors hover:bg-gray-50">
              <td className="px-6 py-4 text-sm text-gray-500">{item.order}</td>
              <td className="px-6 py-4 text-sm text-gray-900">{enumLabel(AGENDA_ITEM_CLASSIFICATION_OPTIONS, item.classification)}</td>
              <td className="px-6 py-4 text-sm text-gray-500">{item.note || '-'}</td>
              <td className="px-6 py-4 text-sm">
                {item.motion_id ? (
                  <Link to={`/mociones/${item.motion_id}`} className="text-gray-900 hover:underline">
                    <ResolvedName entityType="motions" id={item.motion_id} />
                  </Link>
                ) : (
                  <span className="text-gray-400">-</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}


function AttendanceTab({ records }: { records: AttendanceRecord[] }) {
  if (records.length === 0) {
    return <div className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">No hay registros de asistencia</div>
  }

  return (
    <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
      <table className="w-full">
        <thead className="border-b border-gray-200 bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Concejal</th>
            <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Estado</th>
            <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Hora de llegada</th>
            <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Hora de salida</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {records.map((record) => (
            <tr key={record.id} className="transition-colors hover:bg-gray-50">
              <td className="px-6 py-4 text-sm text-gray-900">
                <ResolvedName entityType="people" id={record.person_id} />
              </td>
              <td className="px-6 py-4 text-sm">
                <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${getAttendanceStatusBadge(record.status)}`}>
                  {enumLabel(ATTENDANCE_STATUS_OPTIONS, record.status)}
                </span>
              </td>
              <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                {record.arrived_at ? new Date(record.arrived_at).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' }) : '-'}
              </td>
              <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                {record.left_at ? new Date(record.left_at).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' }) : '-'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function VotesTab({ votes }: { votes: VoteEvent[] }) {
  if (votes.length === 0) {
    return <div className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">No hay votaciones registradas</div>
  }

  return (
    <div className="space-y-4">
      {votes.map((vote) => (
        <div key={vote.id} className="rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-semibold text-gray-900">
              {vote.identifier || 'Votacion'}
            </h3>
            <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
              vote.result === 'pass' ? 'bg-green-100 text-green-700' :
              vote.result === 'fail' ? 'bg-red-100 text-red-700' :
              'bg-gray-100 text-gray-600'
            }`}>
              {enumLabel(RESULT_OPTIONS, vote.result, 'Pendiente')}
            </span>
          </div>
          {vote.counts && vote.counts.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-3 text-sm">
              {vote.counts.map((count: Record<string, unknown>, i: number) => (
                <span key={i} className="rounded-full bg-gray-100 px-3 py-1 text-gray-700">
                  {enumLabel(VOTE_OPTION_OPTIONS, String(count.option || ''))}: {String(count.value ?? '')}
                </span>
              ))}
            </div>
          )}
          {vote.classification && (
            <p className="mt-2 text-xs text-gray-400">{enumLabel(VOTE_EVENT_CLASSIFICATION_OPTIONS, vote.classification)}</p>
          )}
        </div>
      ))}
    </div>
  )
}

function MinutesTab({ minutes }: { minutes: Minutes[] }) {
  if (minutes.length === 0) {
    return <div className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">No hay acta registrada</div>
  }

  return (
    <div className="space-y-4">
      {minutes.map((min) => (
        <div key={min.id} className="rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm font-medium text-gray-500">Acta</span>
            <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
              min.approval_status === 'approved' ? 'bg-green-100 text-green-700' :
              min.approval_status === 'rejected' ? 'bg-red-100 text-red-700' :
              'bg-yellow-100 text-yellow-700'
            }`}>
              {enumLabel(MINUTES_APPROVAL_STATUS_OPTIONS, min.approval_status)}
            </span>
          </div>
          {min.text ? (
            <p className="text-sm text-gray-700 whitespace-pre-wrap">{min.text}</p>
          ) : (
            <p className="text-sm text-gray-400">Sin contenido de texto</p>
          )}
        </div>
      ))}
    </div>
  )
}

function SpeechesTab({ speeches }: { speeches: Speech[] }) {
  if (speeches.length === 0) {
    return <div className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">No hay discursos registrados</div>
  }

  return (
    <div className="space-y-3">
      {speeches.map((speech) => (
        <div key={speech.id} className="rounded-lg border border-gray-200 bg-white p-4">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
            <span className="font-medium text-gray-900">
              <ResolvedName entityType="people" id={speech.speaker_id} />
            </span>
            {speech.type && (
              <span className="text-xs text-gray-400">({enumLabel(SPEECH_TYPE_OPTIONS, speech.type)})</span>
            )}
          </div>
          {speech.text && (
            <p className="mt-1 text-sm text-gray-600">
              {speech.text.length > 200 ? speech.text.substring(0, 200) + '...' : speech.text}
            </p>
          )}
          {speech.title && (
            <p className="mt-1 text-xs text-gray-400">{speech.title}</p>
          )}
        </div>
      ))}
    </div>
  )
}
