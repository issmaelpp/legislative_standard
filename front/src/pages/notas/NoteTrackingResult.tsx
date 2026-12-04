import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import type { CitizenNoteTrackingRead } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import { CITIZEN_NOTE_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function statusInfo(status: string) {
  switch (status) {
    case 'received':
      return { label: 'Recibida', description: 'Su nota fue registrada en Recepcion y esta pendiente de revision.', color: 'bg-slate-100 text-slate-700 border-slate-300' }
    case 'in_presidency': case 'in_secretariat': case 'in_agenda':
      return { label: 'En Proceso', description: 'Su nota esta siendo analizada por el personal del Concejo Deliberante.', color: 'bg-blue-100 text-blue-700 border-blue-300' }
    case 'in_session': case 'in_committee': case 'dispatched': case 'in_voting':
      return { label: 'En Tratamiento', description: 'Su nota esta siendo evaluada por los concejales en sesion legislativa.', color: 'bg-amber-100 text-amber-700 border-amber-300' }
    case 'resolved':
      return { label: 'Resuelta', description: 'Su nota fue aprobada por el Concejo Deliberante.', color: 'bg-green-100 text-green-700 border-green-300' }
    case 'rejected':
      return { label: 'Rechazada', description: 'Su nota no fue aprobada por el Concejo Deliberante.', color: 'bg-red-100 text-red-700 border-red-300' }
    case 'archived':
      return { label: 'Archivada', description: 'Su nota fue archivada. Si tiene dudas, comuniquese con el Concejo.', color: 'bg-gray-100 text-gray-600 border-gray-300' }
    case 'derived_to_dem': case 'completed':
      return { label: 'Derivada al Municipio', description: 'Su nota fue enviada al Departamento Ejecutivo Municipal para continuar el tramite.', color: 'bg-purple-100 text-purple-700 border-purple-300' }
    default:
      return { label: enumLabel(CITIZEN_NOTE_STATUS_OPTIONS, status), description: '', color: 'bg-gray-100 text-gray-600 border-gray-300' }
  }
}

export default function NoteTrackingResult() {
  const { tracking } = useParams<{ tracking: string }>()
  const [note, setNote] = useState<CitizenNoteTrackingRead | null>(null)
  const [error, setError] = useState('')
  const { loading, markLoaded } = useRequestLoading(tracking ?? null)

  useEffect(() => {
    if (!tracking) return
    api.get<CitizenNoteTrackingRead>(`/notas/tracking/${tracking}`)
      .then((res) => {
        setNote(res.data)
        setError('')
      })
      .catch(() => setError('No se encontro una nota con ese numero de tracking.'))
      .finally(markLoaded)
  }, [tracking, markLoaded])

  if (loading) return <LoadingSpinner />
  if (error || !note) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center px-4">
        <div className="w-full max-w-lg text-center">
          <div className="rounded-lg border border-red-200 bg-red-50 p-6">
            <p className="text-red-700">{error || 'Nota no encontrada'}</p>
          </div>
          <Link to="/seguimiento" className="mt-4 inline-block text-sm text-blue-600 hover:text-blue-800">&larr; Volver a consultar</Link>
        </div>
      </div>
    )
  }

  const info = statusInfo(note.status)

  return (
    <div className="mx-auto max-w-2xl space-y-6 px-4 py-8">
      <Link to="/seguimiento" className="text-sm text-gray-500 hover:text-gray-900">&larr; Nueva consulta</Link>

      <div className={`rounded-lg border p-6 ${info.color}`}>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium opacity-75">Estado de su nota</p>
            <h1 className="mt-1 text-2xl font-bold">{info.label}</h1>
          </div>
          {note.is_urgent && (
            <span className="rounded-full bg-red-200 px-3 py-1 text-xs font-medium text-red-800">Urgente</span>
          )}
        </div>
        <p className="mt-2 text-sm opacity-80">{info.description}</p>
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-gray-900">Numero de Tracking</h2>
        <p className="mt-2 text-2xl font-mono font-bold text-gray-900">{note.tracking_number}</p>
      </div>

      <div className="grid gap-6 sm:grid-cols-2">
        {note.received_at && (
          <div className="rounded-lg border border-gray-200 bg-white p-4">
            <p className="text-xs font-medium uppercase text-gray-400">Fecha de Recepcion</p>
            <p className="mt-1 text-sm font-medium text-gray-900">{new Date(note.received_at).toLocaleDateString('es-AR', { year: 'numeric', month: 'long', day: 'numeric' })}</p>
          </div>
        )}
        {note.resolution_date && (
          <div className="rounded-lg border border-gray-200 bg-white p-4">
            <p className="text-xs font-medium uppercase text-gray-400">Fecha de Resolucion</p>
            <p className="mt-1 text-sm font-medium text-gray-900">{new Date(note.resolution_date).toLocaleDateString('es-AR', { year: 'numeric', month: 'long', day: 'numeric' })}</p>
          </div>
        )}
      </div>

      {note.resolution_text && (
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Resolucion</h2>
          <p className="mt-3 text-sm text-gray-600 whitespace-pre-wrap">{note.resolution_text}</p>
        </div>
      )}

      {note.derived_to_dem && (
        <div className="rounded-lg border border-purple-200 bg-purple-50 p-4">
          <p className="text-sm font-medium text-purple-800">
            Su nota fue derivada al Municipio para continuar el tramite.
          </p>
        </div>
      )}

      {note.timeline && note.timeline.length > 0 && (
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Historial de Estados</h2>
          <div className="mt-4 space-y-3">
            {note.timeline.map((entry, i) => (
              <div key={i} className="flex items-start gap-3">
                <div className="flex flex-col items-center">
                  <div className="h-3 w-3 rounded-full bg-blue-500" />
                  {i < note.timeline.length - 1 && <div className="h-full w-0.5 bg-blue-200" />}
                </div>
                <div className="pb-4">
                  <p className="text-sm font-medium text-gray-900">{enumLabel(CITIZEN_NOTE_STATUS_OPTIONS, entry.status)}</p>
                  <p className="text-xs text-gray-500">{new Date(entry.changed_at).toLocaleDateString('es-AR', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' })}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="rounded-lg border border-gray-200 bg-gray-50 p-6 text-center">
        <p className="text-sm text-gray-500">
          Si necesita mas informacion, acerquese al Concejo Deliberante, Madariaga 737, Paso de los Libres, de lunes a viernes de 8:00 a 13:00.
        </p>
      </div>
    </div>
  )
}
