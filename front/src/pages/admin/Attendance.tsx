import { useCallback, useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { AttendanceRecord } from '@/types/models'
import { ATTENDANCE_STATUS_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Pagination from '@/components/shared/Pagination'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const STATUS_FILTER_OPTIONS = [
  { value: '', label: 'Todos los estados' },
  ...ATTENDANCE_STATUS_OPTIONS,
]

const STATUS_BADGE: Record<string, string> = {
  present: 'inline-flex rounded-full px-2 py-0.5 text-xs font-medium bg-green-100 text-green-800',
  absent_without_notice: 'inline-flex rounded-full px-2 py-0.5 text-xs font-medium bg-red-100 text-red-800',
  absent_with_notice: 'inline-flex rounded-full px-2 py-0.5 text-xs font-medium bg-yellow-100 text-yellow-800',
  absent_with_permission: 'inline-flex rounded-full px-2 py-0.5 text-xs font-medium bg-blue-100 text-blue-800',
  absent_without_permission: 'inline-flex rounded-full px-2 py-0.5 text-xs font-medium bg-red-100 text-red-800',
}

interface PersonAbsence {
  person_id: string
  name: string
  max_consecutive: number
  alternating_count: number
  notable: boolean
  detail: Array<{ event_id: string; date?: string; status: string }>
}

const EMPTY_FORM = {
  event_id: '',
  person_id: '',
  status: '',
  arrived_at: '',
  left_at: '',
  justification: '',
}

export default function Attendance() {
  const [records, setRecords] = useState<AttendanceRecord[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<AttendanceRecord | null>(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)
  const [filterEventId, setFilterEventId] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [page, setPage] = useState(1)
  const [limit, setLimit] = useState(25)
  const [hasMore, setHasMore] = useState(true)
  const [notableAbsences, setNotableAbsences] = useState<PersonAbsence[]>([])
  const [showNotableAbsences, setShowNotableAbsences] = useState(false)
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterEventId, filterStatus, page, limit]))

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = {
        offset: (page - 1) * limit,
        limit: limit + 1,
      }
      if (filterEventId) params.event_id = filterEventId
      if (filterStatus) params.status = filterStatus
      const res = await api.get<{ items?: AttendanceRecord[] } | AttendanceRecord[]>('/attendance/', { params })
      const data = Array.isArray(res.data) ? res.data : (res.data.items || [])
      setHasMore(data.length > limit)
      setRecords(data.slice(0, limit))
    } catch {
      setRecords([])
      setHasMore(false)
    } finally {
      markLoaded()
    }
  }, [filterEventId, filterStatus, limit, markLoaded, page])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    setForm(EMPTY_FORM)
    setShowForm(true)
  }

  function openEdit(record: AttendanceRecord) {
    setEditing(record)
    setForm({
      event_id: record.event_id,
      person_id: record.person_id,
      status: record.status,
      arrived_at: record.arrived_at || '',
      left_at: record.left_at || '',
      justification: record.justification || '',
    })
    setShowForm(true)
  }

  function updateField(field: string) {
    return (value: string) => setForm((prev) => ({ ...prev, [field]: value }))
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setSaving(true)
    const payload: Record<string, unknown> = {}
    if (form.event_id) payload.event_id = form.event_id
    if (form.person_id) payload.person_id = form.person_id
    if (form.status) payload.status = form.status
    if (form.arrived_at) payload.arrived_at = form.arrived_at
    if (form.left_at) payload.left_at = form.left_at
    if (form.justification) payload.justification = form.justification
    try {
      if (editing) {
        await api.put(`/attendance/${editing.id}`, payload)
      } else {
        await api.post('/attendance/', payload)
      }
      setShowForm(false)
      load()
      toast.success(editing ? 'Asistencia actualizada' : 'Asistencia registrada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar este registro de asistencia?')) return
    try {
      await api.delete(`/attendance/${id}`)
      load()
      toast.success('Registro eliminado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al eliminar')
    }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Asistencia</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nuevo Registro
        </button>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[280px]">
          <label className="block text-sm font-medium text-gray-700">Evento</label>
          <RelatedEntitySelect
            entityType="events"
            value={filterEventId || null}
            onChange={(v) => { setFilterEventId(v || ''); setPage(1) }}
            placeholder="Filtrar por evento..."
          />
        </div>
        <div className="w-full sm:w-64">
          <Field
            label="Estado"
            value={filterStatus}
            onChange={(v) => { setFilterStatus(v); setPage(1) }}
            options={STATUS_FILTER_OPTIONS}
          />
        </div>
        <button
          onClick={() => { setFilterEventId(''); setFilterStatus(''); setPage(1) }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar' : 'Nuevo'} Registro</h2>
            <button type="button" onClick={() => { setShowForm(false); setForm(EMPTY_FORM) }} className="text-sm text-gray-500 hover:text-gray-700">Cancelar</button>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Evento<span className="ml-0.5 text-red-500">*</span>
              </label>
              <RelatedEntitySelect
                entityType="events"
                value={form.event_id || null}
                onChange={updateField('event_id')}
                placeholder="Buscar evento..."
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Persona<span className="ml-0.5 text-red-500">*</span>
              </label>
              <RelatedEntitySelect
                entityType="people"
                value={form.person_id || null}
                onChange={updateField('person_id')}
                placeholder="Buscar persona..."
                required
              />
            </div>
            <Field
              label="Estado"
              value={form.status}
              onChange={updateField('status')}
              options={ATTENDANCE_STATUS_OPTIONS}
              required
            />
            <Field
              label="Hora de llegada"
              value={form.arrived_at}
              onChange={updateField('arrived_at')}
              type="datetime-local"
            />
            <Field
              label="Hora de salida"
              value={form.left_at}
              onChange={updateField('left_at')}
              type="datetime-local"
            />
          </div>
          <Field
            label="Justificacion"
            value={form.justification}
            onChange={updateField('justification')}
            textarea
            rows={3}
            placeholder="Motivo de la ausencia..."
          />
          <div className="flex gap-2">
            <button type="submit" disabled={saving}
              className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
              {saving ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
            </button>
            <button type="button" onClick={() => { setShowForm(false); setForm(EMPTY_FORM) }}
              className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
              Cancelar
            </button>
          </div>
        </form>
      )}

      {records.length === 0 ? (
        <EmptyState title="No hay registros de asistencia" description="Registra la primera asistencia" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Evento</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Persona</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Estado</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Llegada</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Salida</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Justificacion</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {records.map((rec) => (
                <tr key={rec.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm text-gray-500"><ResolvedName entityType="events" id={rec.event_id} /></td>
                  <td className="px-4 py-3 text-sm font-medium text-gray-900"><ResolvedName entityType="people" id={rec.person_id} /></td>
                  <td className="px-4 py-3 text-sm">
                    <span className={STATUS_BADGE[rec.status] || 'inline-flex rounded-full px-2 py-0.5 text-xs font-medium bg-gray-100 text-gray-800'}>
                      {enumLabel(ATTENDANCE_STATUS_OPTIONS, rec.status)}
                    </span>
                  </td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell">{rec.arrived_at || '-'}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell">{rec.left_at || '-'}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell max-w-xs truncate">{rec.justification || '-'}</td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => openEdit(rec)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Editar</button>
                      <button onClick={() => handleDelete(rec.id)} className="text-xs font-medium text-red-600 hover:text-red-800">Eliminar</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <Pagination page={page} limit={limit} hasMore={hasMore} onPageChange={(p, l) => { setPage(p); setLimit(l) }} />
        </div>
      )}

      <div className="rounded-lg border border-gray-200 bg-white p-4">
        <button
          onClick={async () => {
            if (!showNotableAbsences) {
              try {
                const res = await api.get('/attendance/notable-absences', { params: { organization_id: filterEventId || 'concejo-deliberante' } })
                setNotableAbsences(res.data || [])
              } catch { setNotableAbsences([]) }
            }
            setShowNotableAbsences(!showNotableAbsences)
          }}
          className="text-sm font-medium text-gray-700 hover:text-gray-900"
        >
          {showNotableAbsences ? '▲ Ocultar' : '▼ Ver'} Inasistencia Notable (Art. 9)
        </button>
        {showNotableAbsences && notableAbsences.length > 0 && (
          <div className="mt-4 space-y-2">
            {notableAbsences.filter(a => a.notable).map((a) => (
              <div key={a.person_id} className="flex items-center gap-3 rounded-md bg-red-50 px-4 py-3 text-sm">
                <span className="h-2 w-2 rounded-full bg-red-500" />
                <span className="font-medium text-gray-900">{a.name}</span>
                <span className="text-red-700">
                  {a.max_consecutive >= 3 ? `${a.max_consecutive} ausencias consecutivas` : `${a.alternating_count} alternadas`}
                </span>
              </div>
            ))}
            {notableAbsences.filter(a => a.notable).length === 0 && (
              <p className="text-sm text-gray-500">Sin inasistencias notables detectadas.</p>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
