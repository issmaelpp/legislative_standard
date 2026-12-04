import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Speech } from '@/types'
import { speechSchema, type SpeechFormValues } from '@/schemas/admin'
import { SPEECH_ROLE_OPTIONS, SPEECH_TYPE_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Pagination from '@/components/shared/Pagination'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: SpeechFormValues = { text: '', event_id: '', speaker_id: '', role: '', attribution_text: '', audience_id: '', audio: '', video: '', title: '', type: '', position: undefined, date: '' }

export default function SpeechesManage() {
  const [speeches, setSpeeches] = useState<Speech[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Speech | null>(null)
  const [filterEvent, setFilterEvent] = useState('')
  const [filterSpeaker, setFilterSpeaker] = useState('')
  const [page, setPage] = useState(1)
  const [limit, setLimit] = useState(25)
  const [hasMore, setHasMore] = useState(true)
  const { loading, markLoaded, markLoading } = useRequestLoading(JSON.stringify([filterEvent, filterSpeaker, page, limit]))

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(speechSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = {
        offset: (page - 1) * limit,
        limit: limit + 1,
      }
      if (filterEvent) params.event_id = filterEvent
      if (filterSpeaker) params.speaker_id = filterSpeaker
      const res = await api.get<{ items?: Speech[] } | Speech[]>('/speeches/', { params })
      const data = Array.isArray(res.data) ? res.data : (res.data.items || [])
      setHasMore(data.length > limit)
      setSpeeches(data.slice(0, limit))
    } catch {
      setSpeeches([])
      setHasMore(false)
    } finally {
      markLoaded()
    }
  }, [filterEvent, filterSpeaker, page, limit, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(s: Speech) {
    setEditing(s)
    reset({
      text: s.text || '',
      event_id: s.event_id || '',
      speaker_id: s.speaker_id || '',
      role: s.role || '',
      attribution_text: s.attribution_text || '',
      audience_id: s.audience_id || '',
      audio: s.audio || '',
      video: s.video || '',
      title: s.title || '',
      type: s.type || '',
      position: s.position || undefined,
      date: s.date || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: SpeechFormValues) => {
    const payload = Object.fromEntries(Object.entries(values).flatMap(([k, v]) => (v !== '' && v !== undefined && v !== null) ? [[k, v]] : []))
    try {
      if (editing) {
        await api.put(`/speeches/${editing.id}`, payload)
      } else {
        await api.post('/speeches/', payload)
      }
      setShowForm(false)
      markLoading()
      load()
      toast.success(editing ? 'Discurso actualizado' : 'Discurso creado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar este discurso?')) return
    await api.delete(`/speeches/${id}`)
    load()
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Discursos</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nuevo Discurso
        </button>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Evento</label>
          <RelatedEntitySelect
            entityType="events"
            value={filterEvent || null}
            onChange={(v) => { setFilterEvent(v || ''); setPage(1) }}
            placeholder="Todos..."
          />
        </div>
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Orador</label>
          <RelatedEntitySelect
            entityType="people"
            value={filterSpeaker || null}
            onChange={(v) => { setFilterSpeaker(v || ''); setPage(1) }}
            placeholder="Todos..."
          />
        </div>
        <button
          onClick={() => { setFilterEvent(''); setFilterSpeaker(''); setPage(1) }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">Orador</label>
              <Controller
                name="speaker_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="people" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar persona..." error={errors.speaker_id?.message} />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Evento</label>
              <Controller
                name="event_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="events" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar evento..." error={errors.event_id?.message} />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Audiencia</label>
              <Controller
                name="audience_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="people" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar persona..." error={errors.audience_id?.message} />
                )}
              />
            </div>
            <Controller name="role" control={control} render={({ field }) => (<Field label="Rol" value={field.value} onChange={field.onChange} options={SPEECH_ROLE_OPTIONS} error={errors.role?.message} />)} />
            <Controller name="title" control={control} render={({ field }) => (<Field label="Titulo" value={field.value} onChange={field.onChange} error={errors.title?.message} />)} />
            <Controller name="type" control={control} render={({ field }) => (<Field label="Tipo" value={field.value} onChange={field.onChange} options={SPEECH_TYPE_OPTIONS} error={errors.type?.message} />)} />
            <Controller name="attribution_text" control={control} render={({ field }) => (<Field label="Atribucion" value={field.value} onChange={field.onChange} error={errors.attribution_text?.message} />)} />
            <Controller name="audio" control={control} render={({ field }) => (<Field label="URL de audio" value={field.value} onChange={field.onChange} error={errors.audio?.message} />)} />
            <Controller name="video" control={control} render={({ field }) => (<Field label="URL de video" value={field.value} onChange={field.onChange} error={errors.video?.message} />)} />
            <Controller
              name="position"
              control={control}
              render={({ field }) => (
                <Field label="Posicion" value={field.value !== undefined ? String(field.value) : ''} onChange={(v) => field.onChange(v === '' ? undefined : Number(v))} type="number" error={errors.position?.message} />
              )}
            />
            <Controller name="date" control={control} render={({ field }) => (<Field label="Fecha" value={field.value} onChange={field.onChange} type="datetime-local" error={errors.date?.message} />)} />
          </div>
          <Controller name="text" control={control} render={({ field }) => (<Field label="Texto" value={field.value} onChange={field.onChange} textarea rows={5} error={errors.text?.message} />)} />
          <div className="flex gap-2">
            <button type="submit" disabled={isSubmitting} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
              {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
            </button>
            <button type="button" onClick={() => setShowForm(false)} className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">Cancelar</button>
          </div>
        </form>
      )}

      {speeches.length === 0 ? (
        <EmptyState title="No hay discursos" description="Crea el primer discurso" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Texto</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Tipo</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Orador</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {speeches.map((s) => (
                <tr key={s.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900">
                    {s.text ? (s.text.length > 60 ? s.text.substring(0, 60) + '...' : s.text) : s.title || '(sin texto)'}
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">{enumLabel(SPEECH_TYPE_OPTIONS, s.type)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell"><ResolvedName entityType="people" id={s.speaker_id} /></td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(s)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(s.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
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
