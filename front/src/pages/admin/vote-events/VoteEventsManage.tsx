import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { VoteEvent } from '@/types'
import { voteEventSchema, type VoteEventFormValues } from '@/schemas/admin'
import { VOTE_EVENT_CLASSIFICATION_OPTIONS, RESULT_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: VoteEventFormValues = {
  identifier: '', motion_id: '', organization_id: '', classification: '',
  result: '', start_date: '', end_date: ''
}

export default function VoteEventsManage() {
  const [events, setEvents] = useState<VoteEvent[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<VoteEvent | null>(null)
  const [filterMotion, setFilterMotion] = useState('')
  const [filterOrg, setFilterOrg] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterMotion, filterOrg]))

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(voteEventSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = { limit: 100 }
      if (filterMotion) params.motion_id = filterMotion
      if (filterOrg) params.organization_id = filterOrg
      const res = await api.get<{ items?: VoteEvent[] }>('/vote-events/', { params })
      setEvents(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setEvents([]) }
    finally { markLoaded() }
  }, [filterMotion, filterOrg, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() { reset(DEFAULTS); setEditing(null); setShowForm(true) }

  function openEdit(ve: VoteEvent) {
    reset({
      identifier: ve.identifier || '', motion_id: ve.motion_id || '',
      organization_id: ve.organization_id || '', start_date: ve.start_date || '',
      end_date: ve.end_date || '', classification: ve.classification || '', result: ve.result || ''
    })
    setEditing(ve); setShowForm(true)
  }

  async function onSubmit(values: VoteEventFormValues) {
    const payload = Object.fromEntries(Object.entries(values).filter(([, v]) => v !== '' && v !== undefined && v !== null))
    try {
      if (editing) await api.put(`/vote-events/${editing.id}`, payload)
      else await api.post('/vote-events/', payload)
      toast.success(editing ? 'Votacion actualizada' : 'Votacion creada')
      setShowForm(false); reset(DEFAULTS); load()
    } catch (err: any) { toast.error(err.userMessage || 'Error al guardar la votacion') }
  }

  async function handleDelete(ve: VoteEvent) {
    if (!confirm('Eliminar este evento de votacion?')) return
    try { await api.delete(`/vote-events/${ve.id}`); load(); toast.success('Votacion eliminada') } catch (err: any) { toast.error(err.userMessage || 'Error al eliminar') }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Gestion de Votaciones</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">Nueva Votacion</button>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Mocion</label>
          <RelatedEntitySelect
            entityType="motions"
            value={filterMotion || null}
            onChange={(v) => setFilterMotion(v || '')}
            placeholder="Todas..."
          />
        </div>
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Organizacion</label>
          <RelatedEntitySelect
            entityType="organizations"
            value={filterOrg || null}
            onChange={(v) => setFilterOrg(v || '')}
            placeholder="Todas..."
          />
        </div>
        <button
          onClick={() => { setFilterMotion(''); setFilterOrg('') }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar' : 'Nueva'} Votacion</h2>
            <button type="button" onClick={() => { setShowForm(false); reset(DEFAULTS) }} className="text-sm text-gray-500 hover:text-gray-700">Cancelar</button>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <Controller
              name="identifier"
              control={control}
              render={({ field }) => (
                <Field label="Identificador" value={field.value} onChange={field.onChange} error={errors.identifier?.message} />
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
            <Controller
              name="classification"
              control={control}
              render={({ field }) => (
                <Field label="Clasificacion" value={field.value} onChange={field.onChange} options={VOTE_EVENT_CLASSIFICATION_OPTIONS} error={errors.classification?.message} />
              )}
            />
            <Controller
              name="result"
              control={control}
              render={({ field }) => (
                <Field label="Resultado" value={field.value} onChange={field.onChange} options={RESULT_OPTIONS} error={errors.result?.message} />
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
          </div>
          <button type="submit" disabled={isSubmitting}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
            {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
          </button>
        </form>
      )}

      {events.length === 0 ? <EmptyState title="Sin votaciones" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">ID</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Mocion</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Resultado</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {events.map((ve) => (
                <tr key={ve.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{ve.id}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell"><ResolvedName entityType="motions" id={ve.motion_id} /></td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                      ve.result === 'pass' ? 'bg-green-100 text-green-700' : ve.result === 'fail' ? 'bg-red-100 text-red-700' : 'bg-gray-100 text-gray-600'
                    }`}>{ve.result ? enumLabel(RESULT_OPTIONS, ve.result) : 'Pendiente'}</span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => openEdit(ve)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Editar</button>
                      <button onClick={() => handleDelete(ve)} className="text-xs font-medium text-red-600 hover:text-red-800">Eliminar</button>
                    </div>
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
