import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Event } from '@/types'
import { eventSchema, type EventFormValues } from '@/schemas/admin'
import { EVENT_CLASSIFICATION_OPTIONS, EVENT_STATUS_OPTIONS, ATTENDANCE_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: EventFormValues = {
  name: '', classification: '', status: '', location: '', start_date: '', end_date: '',
  organization_id: '', parent_id: '', description: ''
}

export default function EventsManage() {
  const [events, setEvents] = useState<Event[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Event | null>(null)
  const [filterOrg, setFilterOrg] = useState('')
  const [filterClassification, setFilterClassification] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterOrg, filterClassification, filterStatus]))
  const [selectedEvent, setSelectedEvent] = useState<Event | null>(null)
  const [activeTab, setActiveTab] = useState(0)
  const [agendaItems, setAgendaItems] = useState<any[]>([])
  const [attendanceItems, setAttendanceItems] = useState<any[]>([])
  const [minutesItems, setMinutesItems] = useState<any[]>([])
  const [speechItems, setSpeechItems] = useState<any[]>([])
  const [relatedLoading, setRelatedLoading] = useState(false)

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(eventSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = { limit: 100 }
      if (filterOrg) params.organization_id = filterOrg
      if (filterClassification) params.classification = filterClassification
      if (filterStatus) params.status = filterStatus
      const res = await api.get<{ items?: Event[] }>('/events/', { params })
      setEvents(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setEvents([]) }
    finally { markLoaded() }
  }, [filterOrg, filterClassification, filterStatus, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  useEffect(() => {
    if (!selectedEvent) return
    const evt = selectedEvent
    async function fetchRelated() {
      setRelatedLoading(true)
      setAgendaItems([])
      setAttendanceItems([])
      setMinutesItems([])
      setSpeechItems([])
      try {
        if (activeTab === 0) {
          const res = await api.get('/agenda-items/', { params: { event_id: evt.id, limit: 50 } })
          setAgendaItems(res.data.items || (Array.isArray(res.data) ? res.data : []))
        } else if (activeTab === 1) {
          const res = await api.get('/attendance/', { params: { event_id: evt.id, limit: 50 } })
          setAttendanceItems(res.data.items || (Array.isArray(res.data) ? res.data : []))
        } else if (activeTab === 2) {
          const res = await api.get('/minutes/', { params: { event_id: evt.id, limit: 50 } })
          setMinutesItems(res.data.items || (Array.isArray(res.data) ? res.data : []))
        } else if (activeTab === 3) {
          const res = await api.get('/speeches/', { params: { event_id: evt.id, limit: 50 } })
          setSpeechItems(res.data.items || (Array.isArray(res.data) ? res.data : []))
        }
      } catch (err: any) {
        toast.error(err.userMessage || 'Error al cargar datos relacionados')
      }
      finally { setRelatedLoading(false) }
    }
    fetchRelated()
  }, [selectedEvent, activeTab])

  function openCreate() { reset(DEFAULTS); setEditing(null); setShowForm(true) }

  function openEdit(ev: Event) {
    reset({
      name: ev.name, description: ev.description || '', classification: ev.classification || '',
      start_date: ev.start_date || '', end_date: ev.end_date || '', status: ev.status || '',
      location: ev.location || '', organization_id: ev.organization_id || '', parent_id: ev.parent_id || ''
    })
    setEditing(ev); setShowForm(true)
  }

  async function onSubmit(values: EventFormValues) {
    const payload = Object.fromEntries(Object.entries(values).filter(([, v]) => v !== '' && v !== undefined && v !== null))
    try {
      if (editing) await api.put(`/events/${editing.id}`, payload)
      else await api.post('/events/', payload)
      toast.success(editing ? 'Sesion actualizada' : 'Sesion creada')
      setShowForm(false); reset(DEFAULTS); load()
    } catch (err: any) { toast.error(err.userMessage || 'Error al guardar la sesion') }
  }

  async function handleDelete(ev: Event) {
    if (!confirm('Eliminar esta sesion?')) return
    try { await api.delete(`/events/${ev.id}`); load(); toast.success('Sesion eliminada') } catch (err: any) { toast.error(err.userMessage || 'Error al eliminar') }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Gestion de Sesiones</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">Nueva Sesion</button>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Organizacion</label>
          <RelatedEntitySelect
            entityType="organizations"
            value={filterOrg || null}
            onChange={(v) => setFilterOrg(v || '')}
            placeholder="Todas..."
          />
        </div>
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Clasificacion</label>
          <select
            value={filterClassification}
            onChange={(e) => setFilterClassification(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          >
            <option value="">Todas...</option>
            {EVENT_CLASSIFICATION_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Estado</label>
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          >
            <option value="">Todos...</option>
            {EVENT_STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <button
          onClick={() => { setFilterOrg(''); setFilterClassification(''); setFilterStatus('') }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar' : 'Nueva'} Sesion</h2>
            <button type="button" onClick={() => { setShowForm(false); reset(DEFAULTS) }} className="text-sm text-gray-500 hover:text-gray-700">Cancelar</button>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Controller
              name="name"
              control={control}
              render={({ field }) => (
                <Field label="Nombre" required value={field.value} onChange={field.onChange} error={errors.name?.message} />
              )}
            />
            <Controller
              name="classification"
              control={control}
              render={({ field }) => (
                <Field label="Clasificacion" value={field.value} onChange={field.onChange} options={EVENT_CLASSIFICATION_OPTIONS} error={errors.classification?.message} />
              )}
            />
            <Controller
              name="status"
              control={control}
              render={({ field }) => (
                <Field label="Estado" value={field.value} onChange={field.onChange} options={EVENT_STATUS_OPTIONS} error={errors.status?.message} />
              )}
            />
            <Controller
              name="location"
              control={control}
              render={({ field }) => (
                <Field label="Ubicacion" value={field.value} onChange={field.onChange} error={errors.location?.message} />
              )}
            />
            <Controller
              name="start_date"
              control={control}
              render={({ field }) => (
                <Field label="Inicio" value={field.value} onChange={field.onChange} type="datetime-local" error={errors.start_date?.message} />
              )}
            />
            <Controller
              name="end_date"
              control={control}
              render={({ field }) => (
                <Field label="Fin" value={field.value} onChange={field.onChange} type="datetime-local" error={errors.end_date?.message} />
              )}
            />
            <div>
              <label className="block text-sm font-medium text-gray-700">Organizacion</label>
              <Controller
                name="organization_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="organizations"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar organizacion..."
                    error={errors.organization_id?.message}
                  />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Sesion Padre</label>
              <Controller
                name="parent_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="events"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar sesion..."
                    error={errors.parent_id?.message}
                  />
                )}
              />
            </div>
          </div>
          <Controller
            name="description"
            control={control}
            render={({ field }) => (
              <Field label="Descripcion" value={field.value} onChange={field.onChange} textarea rows={3} error={errors.description?.message} />
            )}
          />
          <button type="submit" disabled={isSubmitting}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
            {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
          </button>
        </form>
      )}

      {events.length === 0 ? <EmptyState title="Sin sesiones" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Nombre</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Estado</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Fecha</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {events.map((ev) => (
                <tr key={ev.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{ev.name}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell">{enumLabel(EVENT_STATUS_OPTIONS, ev.status)}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell">{ev.start_date || '-'}</td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => openEdit(ev)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Editar</button>
                      <button onClick={() => { setSelectedEvent(ev); setActiveTab(0) }} className="text-xs font-medium text-green-600 hover:text-green-800">Detalle</button>
                      <button onClick={() => handleDelete(ev)} className="text-xs font-medium text-red-600 hover:text-red-800">Eliminar</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selectedEvent && (
        <div className="rounded-lg border border-gray-200 bg-white">
          <div className="border-b border-gray-200 px-4 py-3">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">{selectedEvent.name}</h3>
              <button onClick={() => setSelectedEvent(null)} className="text-sm text-gray-500 hover:text-gray-700">Cerrar</button>
            </div>
          </div>
          <div className="border-b border-gray-200">
            <nav className="flex gap-0">
              {['Agenda', 'Asistencia', 'Acta', 'Discursos'].map((tab, i) => (
                <button key={i} onClick={() => setActiveTab(i)}
                  className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                    activeTab === i ? 'border-gray-900 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700'
                  }`}>
                  {tab}
                </button>
              ))}
            </nav>
          </div>
          <div className="p-4">
            {relatedLoading ? <LoadingSpinner /> : (
              <>
                {activeTab === 0 && (
                  agendaItems.length === 0 ? <EmptyState title="Sin agenda" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200"><tr><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Asunto</th><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Orden</th></tr></thead>
                      <tbody className="divide-y divide-gray-100">
                        {agendaItems.map((a: any) => (<tr key={a.id}><td className="px-2 py-2 text-sm"><ResolvedName entityType="motions" id={a.motion_id} /></td><td className="px-2 py-2 text-sm text-gray-500">{a.order ?? '-'}</td></tr>))}
                      </tbody>
                    </table>
                  )
                )}
                {activeTab === 1 && (
                  attendanceItems.length === 0 ? <EmptyState title="Sin asistencia" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200"><tr><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Persona</th><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Estado</th></tr></thead>
                      <tbody className="divide-y divide-gray-100">
                        {attendanceItems.map((a: any) => (<tr key={a.id}><td className="px-2 py-2 text-sm"><ResolvedName entityType="people" id={a.person_id} /></td><td className="px-2 py-2 text-sm text-gray-500">{enumLabel(ATTENDANCE_STATUS_OPTIONS, a.status)}</td></tr>))}
                      </tbody>
                    </table>
                  )
                )}
                {activeTab === 2 && (
                  minutesItems.length === 0 ? <EmptyState title="Sin actas" /> : (
                    <div className="space-y-4">
                      {minutesItems.map((m: any) => (<div key={m.id} className="rounded border border-gray-100 p-3"><p className="whitespace-pre-wrap text-sm text-gray-700">{m.text || m.content || JSON.stringify(m)}</p></div>))}
                    </div>
                  )
                )}
                {activeTab === 3 && (
                  speechItems.length === 0 ? <EmptyState title="Sin discursos" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200"><tr><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Orador</th><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Texto</th></tr></thead>
                      <tbody className="divide-y divide-gray-100">
                        {speechItems.map((s: any) => (<tr key={s.id}><td className="px-2 py-2 text-sm"><ResolvedName entityType="people" id={s.speaker_id} /></td><td className="px-2 py-2 text-sm text-gray-500 truncate max-w-xs">{s.text || s.content || '-'}</td></tr>))}
                      </tbody>
                    </table>
                  )
                )}
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
