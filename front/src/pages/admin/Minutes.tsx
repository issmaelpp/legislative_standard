import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Minutes, MinutesVersion } from '@/types/models'
import { MINUTES_APPROVAL_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Pagination from '@/components/shared/Pagination'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const STATUS_COLORS: Record<string, string> = {
  pending: 'bg-yellow-100 text-yellow-800',
  approved: 'bg-green-100 text-green-800',
  approved_with_corrections: 'bg-orange-100 text-orange-800',
}

const TEMPLATE_HINT = `Secciones requeridas (Art. 20 del Reglamento):

1. ASISTENCIA — Concejales presentes y ausentes (con aviso / sin aviso / con autorizacion / sin ella)
2. APERTURA — Hora y lugar
3. ACTA ANTERIOR — Observaciones, correcciones y aprobacion
4. ASUNTOS TRATADOS — Comunicaciones y proyectos, y su distribucion o resolucion
5. DISCUSION — Orden y forma, oradores y fundamentos principales
6. RESOLUCIONES — Lo resuelto en cada asunto
7. CIERRE — Hora`

const SKELETON_TEXT = `ACTA DE SESION — [nombre del evento]

1. ASISTENCIA — Concejales presentes y ausentes (con aviso / sin aviso / con autorizacion / sin ella):

2. APERTURA — Hora y lugar:

3. ACTA ANTERIOR — Observaciones, correcciones y aprobacion:

4. ASUNTOS TRATADOS — Comunicaciones y proyectos, y su distribucion o resolucion:

5. DISCUSION — Orden y forma, oradores y fundamentos principales:

6. RESOLUCIONES — Lo resuelto en cada asunto:

7. CIERRE — Hora:`

const minutesSchema = z.object({
  event_id: z.string().min(1, 'El evento es obligatorio'),
  approved_at_event_id: z.string().optional().default(''),
  recorded_by_id: z.string().optional().default(''),
  approval_status: z.string().optional().default(''),
  text: z.string().optional().default(''),
})

type MinutesFormValues = z.infer<typeof minutesSchema>

const DEFAULTS: MinutesFormValues = {
  event_id: '',
  approved_at_event_id: '',
  recorded_by_id: '',
  approval_status: '',
  text: '',
}

export default function MinutesManage() {
  const [items, setItems] = useState<Minutes[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Minutes | null>(null)
  const [eventFilter, setEventFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [page, setPage] = useState(1)
  const [limit, setLimit] = useState(25)
  const [hasMore, setHasMore] = useState(true)
  const [showingVersions, setShowingVersions] = useState<string | null>(null)
  const [versions, setVersions] = useState<MinutesVersion[]>([])
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([eventFilter, statusFilter, page, limit]))

  const { control, handleSubmit, reset, setValue, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(minutesSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = {
        offset: (page - 1) * limit,
        limit: limit + 1,
      }
      if (eventFilter) params.event_id = eventFilter
      if (statusFilter) params.approval_status = statusFilter

      const res = await api.get<{ items?: Minutes[] } | Minutes[]>('/minutes/', { params })
      const data = Array.isArray(res.data) ? res.data : (res.data.items || [])
      setHasMore(data.length > limit)
      setItems(data.slice(0, limit))
    } catch {
      setItems([])
      setHasMore(false)
    } finally {
      markLoaded()
    }
  }, [eventFilter, limit, markLoaded, page, statusFilter])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(m: Minutes) {
    setEditing(m)
    reset({
      event_id: m.event_id,
      approved_at_event_id: m.approved_at_event_id || '',
      recorded_by_id: m.recorded_by_id || '',
      approval_status: m.approval_status,
      text: m.text || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: MinutesFormValues) => {
    const payload = Object.fromEntries(
      Object.entries(values).flatMap(([k, v]) => {
        if (v === '' || v === undefined || v === null) return []
        return [[k, v]]
      })
    )

    try {
      if (editing) {
        await api.put(`/minutes/${editing.id}`, payload)
      } else {
        await api.post('/minutes/', payload)
      }
      setShowForm(false)
      load()
      toast.success(editing ? 'Acta actualizada' : 'Acta creada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleApprove(m: Minutes) {
    if (!confirm('Aprobar esta acta?')) return
    try {
      await api.patch(`/minutes/${m.id}`, { approval_status: 'approved' })
      toast.success('Acta aprobada')
      load()
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al aprobar')
    }
  }

  async function handleDelete(m: Minutes) {
    if (!confirm('Eliminar esta acta?')) return
    try {
      await api.delete(`/minutes/${m.id}`)
      toast.success('Acta eliminada')
      load()
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al eliminar')
    }
  }

  async function handleSign(m: Minutes) {
    try {
      await api.post(`/minutes/${m.id}/sign`)
      toast.success('Acta firmada')
      load()
    } catch (err: any) { toast.error(err.userMessage || 'Error al firmar') }
  }

  async function handleCountersign(m: Minutes) {
    try {
      await api.post(`/minutes/${m.id}/countersign`)
      toast.success('Acta refrendada')
      load()
    } catch (err: any) { toast.error(err.userMessage || 'Error al refrendar') }
  }

  async function handleVersions(m: Minutes) {
    if (showingVersions === m.id) {
      setShowingVersions(null)
      return
    }
    setShowingVersions(m.id)
    try {
      const res = await api.get<MinutesVersion[]>(`/minutes/${m.id}/versions`)
      setVersions(Array.isArray(res.data) ? res.data : [])
    } catch { setVersions([]) }
  }

  function signatureBadge(status: string) {
    if (status === 'countersigned') return <span className="rounded-full bg-green-100 px-2 py-0.5 text-xs font-medium text-green-700">Refrendada</span>
    if (status === 'signed') return <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-700">Firmada</span>
    return <span className="rounded-full bg-gray-100 px-2 py-0.5 text-xs font-medium text-gray-500">Sin firmar</span>
  }

  if (loading && items.length === 0) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Gestion de Actas</h1>
        <button
          onClick={openCreate}
          className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800"
        >
          Nueva Acta
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar' : 'Nueva'} Acta</h2>
            <button
              type="button"
              onClick={() => { setShowForm(false); reset(DEFAULTS) }}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              Cancelar
            </button>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Evento <span className="text-red-500">*</span>
              </label>
              <Controller
                name="event_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="events"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar evento..."
                    error={errors.event_id?.message}
                  />
                )}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">Evento de aprobacion</label>
              <Controller
                name="approved_at_event_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="events"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar evento..."
                    error={errors.approved_at_event_id?.message}
                  />
                )}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">Registrado por</label>
              <Controller
                name="recorded_by_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="people"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar persona..."
                    error={errors.recorded_by_id?.message}
                  />
                )}
              />
            </div>

            <Controller
              name="approval_status"
              control={control}
              render={({ field }) => (
                <Field
                  label="Estado de aprobacion"
                  value={field.value}
                  onChange={field.onChange}
                  options={MINUTES_APPROVAL_STATUS_OPTIONS}
                  error={errors.approval_status?.message}
                />
              )}
            />
          </div>

          <div>
            <Controller
              name="text"
              control={control}
              render={({ field }) => (
                <Field
                  label="Texto del acta"
                  value={field.value}
                  onChange={field.onChange}
                  textarea
                  rows={16}
                  placeholder="Redacte el acta aqui..."
                  error={errors.text?.message}
                />
              )}
            />
            <details className="mt-2">
              <summary className="cursor-pointer text-sm font-medium text-gray-600 hover:text-gray-900">
                Plantilla sugerida
              </summary>
              <pre className="mt-2 whitespace-pre-wrap rounded-md border border-gray-200 bg-gray-50 p-3 text-xs text-gray-600">
                {TEMPLATE_HINT}
              </pre>
            </details>
            <button
              type="button"
              onClick={() => setValue('text', SKELETON_TEXT)}
              className="mt-3 rounded-md border border-gray-300 bg-white px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50"
            >
              Insertar esqueleto de 7 secciones
            </button>
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50"
          >
            {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
          </button>
        </form>
      )}

      <div className="flex gap-3">
        <div className="w-64">
          <RelatedEntitySelect
            entityType="events"
            value={eventFilter || null}
            onChange={(v) => { setEventFilter(v || ''); setPage(1) }}
            placeholder="Filtrar por evento..."
          />
        </div>
        <div className="w-64">
          <select
            value={statusFilter}
            onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          >
            <option value="">Todos los estados</option>
            {MINUTES_APPROVAL_STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
      </div>

      {items.length === 0 ? (
        <EmptyState title="Sin actas" description="Crea la primera acta" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Evento</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Estado</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Firma</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Registrado por</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {items.map((m) => (
                <tr key={m.id} className="hover:bg-gray-50">
                  <td className="max-w-xs truncate px-4 py-3 text-sm font-medium text-gray-900"><ResolvedName entityType="events" id={m.event_id} /></td>
                  <td className="px-4 py-3">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[m.approval_status] || 'bg-gray-100 text-gray-800'}`}>
                      {enumLabel(MINUTES_APPROVAL_STATUS_OPTIONS, m.approval_status)}
                    </span>
                  </td>
                  <td className="px-4 py-3">{signatureBadge(m.signature_status)}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell"><ResolvedName entityType="people" id={m.recorded_by_id} /></td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      {m.approval_status !== 'approved' && (
                        <button
                          onClick={() => handleApprove(m)}
                          className="text-xs font-medium text-green-600 hover:text-green-800"
                        >
                          Aprobar
                        </button>
                      )}
                      {m.approval_status !== 'pending' && m.signature_status === 'unsigned' && (
                        <button onClick={() => handleSign(m)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Firmar</button>
                      )}
                      {m.signature_status === 'signed' && (
                        <button onClick={() => handleCountersign(m)} className="text-xs font-medium text-purple-600 hover:text-purple-800">Refrendar</button>
                      )}
                      <button onClick={() => handleVersions(m)} className="text-xs font-medium text-amber-600 hover:text-amber-800">Historial</button>
                      <button
                        onClick={() => openEdit(m)}
                        className="text-xs font-medium text-blue-600 hover:text-blue-800"
                      >
                        Editar
                      </button>
                      <button
                        onClick={() => handleDelete(m)}
                        className="text-xs font-medium text-red-600 hover:text-red-800"
                      >
                        Eliminar
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <Pagination page={page} limit={limit} hasMore={hasMore} onPageChange={(p, l) => { setPage(p); setLimit(l) }} />
        </div>
      )}
      {showingVersions && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-6">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-amber-900">Historial de Versiones</h3>
            <button onClick={() => setShowingVersions(null)} className="text-sm text-amber-700 hover:text-amber-900">Cerrar</button>
          </div>
          <p className="mt-1 text-xs text-amber-600">Integridad tecnica del documento. La firma digital con validez legal (Ley 25.506) se habilita con la reforma de la Carta Organica.</p>
          {versions.length === 0 ? (
            <p className="mt-4 text-sm text-amber-700">Sin versiones anteriores</p>
          ) : (
            <div className="mt-4 space-y-3">
              {versions.map((v) => (
                <details key={v.id} className="rounded border border-amber-200 bg-white p-3">
                  <summary className="cursor-pointer text-sm font-medium text-gray-900">
                    {new Date(v.created_at).toLocaleString('es-AR')} — {enumLabel(MINUTES_APPROVAL_STATUS_OPTIONS, v.approval_status_snapshot)}
                  </summary>
                  <pre className="mt-2 max-h-60 overflow-y-auto whitespace-pre-wrap rounded bg-gray-50 p-3 text-xs text-gray-600">{v.text || '(sin texto)'}</pre>
                </details>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
