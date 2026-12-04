import { useEffect, useState, useCallback } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { AgendaItem } from '@/types'
import { agendaItemSchema, type AgendaItemFormValues } from '@/schemas/admin'
import { AGENDA_ITEM_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Pagination from '@/components/shared/Pagination'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: AgendaItemFormValues = {
  event_id: '',
  order: 0,
  classification: '',
  motion_id: '',
  has_committee_report: false,
  note: '',
}

export default function AgendaItems() {
  const [items, setItems] = useState<AgendaItem[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<AgendaItem | null>(null)
  const [eventFilter, setEventFilter] = useState('')
  const [page, setPage] = useState(1)
  const [limit, setLimit] = useState(25)
  const [hasMore, setHasMore] = useState(true)
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([eventFilter, page, limit]))

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(agendaItemSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = {
        offset: (page - 1) * limit,
        limit: limit + 1,
      }
      if (eventFilter) params.event_id = eventFilter
      const res = await api.get<{ items?: AgendaItem[] } | AgendaItem[]>('/agenda-items/', { params })
      const data = Array.isArray(res.data) ? res.data : (res.data.items || [])
      setHasMore(data.length > limit)
      setItems(data.slice(0, limit))
    } catch {
      setItems([])
      setHasMore(false)
    } finally {
      markLoaded()
    }
  }, [eventFilter, limit, markLoaded, page])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    const maxOrder = items.length > 0 ? Math.max(...items.map((i) => i.order)) : -1
    reset({ ...DEFAULTS, order: maxOrder + 1, event_id: eventFilter })
    setShowForm(true)
  }

  function openEdit(item: AgendaItem) {
    setEditing(item)
    reset({
      event_id: item.event_id,
      order: item.order,
      classification: item.classification,
      motion_id: item.motion_id || '',
      has_committee_report: item.has_committee_report,
      note: item.note || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: AgendaItemFormValues) => {
    const payload = Object.fromEntries(
      Object.entries(values).flatMap(([k, v]) => {
        if (v === '' || v === undefined || v === null) return []
        return [[k, v]]
      })
    )
    try {
      if (editing) {
        await api.put(`/agenda-items/${editing.id}`, payload)
      } else {
        await api.post('/agenda-items/', payload)
      }
      setShowForm(false)
      load()
      toast.success(editing ? 'Item actualizado' : 'Item creado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar este item de la agenda?')) return
    try {
      await api.delete(`/agenda-items/${id}`)
      load()
      toast.success('Item eliminado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al eliminar')
    }
  }

  async function moveItem(item: AgendaItem, direction: 'up' | 'down') {
    const newOrder = direction === 'up' ? item.order - 1 : item.order + 1
    try {
      await api.put(`/agenda-items/${item.id}`, { order: newOrder })
      load()
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al modificar orden')
    }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Agenda</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nuevo Item
        </button>
      </div>

      <div className="max-w-md">
        <label className="block text-sm font-medium text-gray-700">Filtrar por Evento</label>
        <RelatedEntitySelect
          entityType="events"
          value={eventFilter || null}
          onChange={(v) => { setEventFilter(v || ''); setPage(1) }}
          placeholder="Todos los eventos..."
        />
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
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
            <Controller
              name="order"
              control={control}
              render={({ field }) => (
                <Field
                  label="Orden"
                  value={field.value !== undefined ? String(field.value) : ''}
                  onChange={(v) => field.onChange(v === '' ? undefined : Number(v))}
                  type="number"
                  required
                  error={errors.order?.message}
                />
              )}
            />
            <Controller
              name="classification"
              control={control}
              render={({ field }) => (
                <Field
                  label="Clasificacion"
                  value={field.value}
                  onChange={field.onChange}
                  options={AGENDA_ITEM_CLASSIFICATION_OPTIONS}
                  required
                  error={errors.classification?.message}
                />
              )}
            />
            <div>
              <label className="block text-sm font-medium text-gray-700">Mocion</label>
              <Controller
                name="motion_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="motions"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar mocion..."
                    error={errors.motion_id?.message}
                  />
                )}
              />
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Controller
              name="has_committee_report"
              control={control}
              render={({ field }) => (
                <>
                  <input
                    type="checkbox"
                    id="has_committee_report"
                    checked={field.value}
                    onChange={(e) => field.onChange(e.target.checked)}
                    className="h-4 w-4 rounded border-gray-300 text-gray-900 focus:ring-gray-500"
                  />
                  <label htmlFor="has_committee_report" className="text-sm font-medium text-gray-700">
                    Tiene Dictamen de Comision
                  </label>
                </>
              )}
            />
          </div>
          <Controller
            name="note"
            control={control}
            render={({ field }) => (
              <Field
                label="Nota"
                value={field.value}
                onChange={field.onChange}
                textarea
                rows={3}
                error={errors.note?.message}
              />
            )}
          />
          <div className="flex gap-2">
            <button type="submit" disabled={isSubmitting} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
              {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
            </button>
            <button type="button" onClick={() => setShowForm(false)} className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
              Cancelar
            </button>
          </div>
        </form>
      )}

      {items.length === 0 ? (
        <EmptyState
          title="No hay items"
          description={eventFilter ? 'Este evento no tiene items en la agenda' : 'Crea el primer item de la agenda'}
        />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Orden</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Clasificacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Evento</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Mocion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Dictamen</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 lg:table-cell">Nota</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900">
                    <div className="flex items-center gap-1">
                      <span className="font-medium tabular-nums">{item.order}</span>
                      <div className="flex flex-col leading-none">
                        <button
                          type="button"
                          onClick={() => moveItem(item, 'up')}
                          className="text-gray-400 hover:text-gray-700"
                          title="Subir"
                        >
                          &#9650;
                        </button>
                        <button
                          type="button"
                          onClick={() => moveItem(item, 'down')}
                          className="text-gray-400 hover:text-gray-700"
                          title="Bajar"
                        >
                          &#9660;
                        </button>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-500">{enumLabel(AGENDA_ITEM_CLASSIFICATION_OPTIONS, item.classification)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell"><ResolvedName entityType="events" id={item.event_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell"><ResolvedName entityType="motions" id={item.motion_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">
                    {item.has_committee_report ? 'Si' : 'No'}
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 lg:table-cell">
                    {item.note ? (item.note.length > 30 ? item.note.substring(0, 30) + '...' : item.note) : '-'}
                  </td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(item)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(item.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <Pagination page={page} limit={limit} hasMore={hasMore} onPageChange={(p, l) => { setPage(p); setLimit(l) }} />
        </div>
      )}
    </div>
  )
}
