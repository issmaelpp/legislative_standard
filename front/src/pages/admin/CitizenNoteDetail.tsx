import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { CitizenNote, GeneratedDocument } from '@/types'
import { CITIZEN_NOTE_STATUS_OPTIONS } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function statusColor(status: string): string {
  switch (status) {
    case 'resolved': case 'completed': return 'bg-green-100 text-green-700'
    case 'rejected': return 'bg-red-100 text-red-700'
    case 'archived': return 'bg-gray-100 text-gray-600'
    case 'received': return 'bg-slate-100 text-slate-700'
    case 'derived_to_dem': return 'bg-purple-100 text-purple-700'
    case 'dispatched': case 'in_voting': case 'in_session': case 'in_committee': return 'bg-amber-100 text-amber-700'
    default: return 'bg-blue-100 text-blue-700'
  }
}

function statusLabel(status: string): string {
  const opt = CITIZEN_NOTE_STATUS_OPTIONS.find(o => o.value === status)
  return opt ? opt.label : status
}

export default function CitizenNoteDetail() {
  const { id } = useParams<{ id: string }>()
  const [note, setNote] = useState<CitizenNote | null>(null)
  const { loading, markLoaded } = useRequestLoading(id ?? null)
  const [generatedDocs, setGeneratedDocs] = useState<GeneratedDocument[]>([])

  useEffect(() => {
    if (!id) return
    api.get<CitizenNote>(`/notas/${id}`)
      .then((res) => setNote(res.data))
      .catch(() => { toast.error('Nota no encontrada'); setNote(null) })
      .finally(markLoaded)
  }, [id, markLoaded])

  useEffect(() => {
    if (!id) return
    api.get<GeneratedDocument[]>('/templates/generated-documents/', { params: { citizen_note_id: id, limit: 50 } })
      .then((res) => setGeneratedDocs(Array.isArray(res.data) ? res.data : []))
      .catch(() => setGeneratedDocs([]))
  }, [id])

  async function handleStatusChange(newStatus: string) {
    if (!note) return
    try {
      const res = await api.patch<CitizenNote>(`/notas/${note.id}`, { status: newStatus })
      setNote(res.data)
      toast.success('Estado actualizado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al cambiar el estado')
    }
  }

  if (loading) return <LoadingSpinner />
  if (!note) {
    return (
      <div className="rounded-lg border border-gray-200 p-8 text-center">
        <p className="text-gray-500">Nota no encontrada</p>
        <Link to="/admin/notas" className="mt-2 inline-block text-sm text-blue-600 hover:text-blue-800">&larr; Volver a Notas</Link>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/admin/notas" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Notas</Link>
          <h1 className="text-2xl font-bold text-gray-900">{note.tracking_number}</h1>
        </div>
        <div className="flex items-center gap-3">
          <span className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ${statusColor(note.status)}`}>
            {statusLabel(note.status)}
          </span>
          {note.is_urgent && <span className="rounded-full bg-red-100 px-3 py-1 text-sm font-medium text-red-700">Urgente</span>}
          <Link to={`/admin/notas/${note.id}/editar`} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
            Editar
          </Link>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-6">
          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Datos del Ciudadano</h2>
            <dl className="mt-3 space-y-3">
              <div><dt className="text-xs font-medium uppercase text-gray-400">Nombre</dt><dd className="mt-0.5 text-sm text-gray-900">{note.citizen_name}</dd></div>
              {note.citizen_phone && <div><dt className="text-xs font-medium uppercase text-gray-400">Telefono</dt><dd className="mt-0.5 text-sm text-gray-900">{note.citizen_phone}</dd></div>}
              {note.citizen_document && <div><dt className="text-xs font-medium uppercase text-gray-400">DNI</dt><dd className="mt-0.5 text-sm text-gray-900">{note.citizen_document}</dd></div>}
              {note.delivered_by_name && <div><dt className="text-xs font-medium uppercase text-gray-400">Entregada por</dt><dd className="mt-0.5 text-sm text-gray-900">{note.delivered_by_name}</dd></div>}
              {note.received_at && <div><dt className="text-xs font-medium uppercase text-gray-400">Fecha de Recepcion</dt><dd className="mt-0.5 text-sm text-gray-900">{new Date(note.received_at).toLocaleString('es-AR')}</dd></div>}
            </dl>
          </div>

          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Contenido de la Nota</h2>
            <p className="mt-3 whitespace-pre-wrap text-sm text-gray-600">{note.text}</p>
          </div>

          {note.internal_notes && (
            <div className="rounded-lg border border-gray-200 bg-yellow-50 p-6">
              <h2 className="text-lg font-semibold text-yellow-800">Notas Internas</h2>
              <p className="mt-3 whitespace-pre-wrap text-sm text-yellow-700">{note.internal_notes}</p>
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Relaciones</h2>
            <dl className="mt-3 space-y-3">
              {note.received_by_id && (
                <div><dt className="text-xs font-medium uppercase text-gray-400">Recibida por</dt><dd className="mt-0.5 text-sm text-gray-900"><ResolvedName entityType="people" id={note.received_by_id} /></dd></div>
              )}
              {note.event_id && (
                <div><dt className="text-xs font-medium uppercase text-gray-400">Sesion</dt><dd className="mt-0.5 text-sm text-gray-900"><ResolvedName entityType="events" id={note.event_id} /></dd></div>
              )}
              {note.committee_organization_id && (
                <div><dt className="text-xs font-medium uppercase text-gray-400">Comision</dt><dd className="mt-0.5 text-sm text-gray-900"><ResolvedName entityType="organizations" id={note.committee_organization_id} /></dd></div>
              )}
              {note.motion_id && (
                <div><dt className="text-xs font-medium uppercase text-gray-400">Resolucion</dt><dd className="mt-0.5 text-sm text-gray-900"><ResolvedName entityType="motions" id={note.motion_id} /></dd></div>
              )}
            </dl>
          </div>

          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Resolucion</h2>
            <dl className="mt-3 space-y-3">
              {note.resolution_text ? (
                <div><dt className="text-xs font-medium uppercase text-gray-400">Texto</dt><dd className="mt-0.5 text-sm text-gray-900">{note.resolution_text}</dd></div>
              ) : (
                <p className="text-sm text-gray-500">Sin resolucion emitida</p>
              )}
              {note.resolution_date && <div><dt className="text-xs font-medium uppercase text-gray-400">Fecha de Resolucion</dt><dd className="mt-0.5 text-sm text-gray-900">{note.resolution_date}</dd></div>}
              {note.derived_to_dem && (
                <div className="rounded-md bg-purple-50 p-3">
                  <p className="text-sm font-medium text-purple-700">Derivada al DEM</p>
                  {note.derived_date && <p className="mt-1 text-xs text-purple-600">Fecha: {note.derived_date}</p>}
                  {note.derived_area && <p className="mt-1 text-xs text-purple-600">Area: {note.derived_area}</p>}
                </div>
              )}
            </dl>
          </div>

          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Cambiar Estado</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {CITIZEN_NOTE_STATUS_OPTIONS.filter(o => o.value !== '').map((opt) => (
                <button key={opt.value}
                  onClick={() => handleStatusChange(opt.value)}
                  disabled={note.status === opt.value}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                    note.status === opt.value
                      ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
                      : 'bg-white border border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}>
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          {generatedDocs.length > 0 && (
            <div className="rounded-lg border border-gray-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-gray-900">Documentos Generados</h2>
              <div className="mt-3 space-y-2">
                {generatedDocs.map((doc) => (
                  <div key={doc.id} className="rounded border border-gray-100 bg-gray-50 p-3">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-gray-900">
                        {doc.document_identifier || doc.id}
                      </span>
                      <span className="text-xs text-gray-400">
                        {new Date(doc.created_at).toLocaleString('es-AR')}
                      </span>
                    </div>
                    {doc.content_hash && (
                      <p className="mt-1 text-xs text-gray-400">SHA-256: {doc.content_hash.slice(0, 16)}...</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
