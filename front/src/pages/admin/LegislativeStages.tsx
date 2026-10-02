import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { LegislativeStage } from '@/types'
import { legislativeStageSchema, type LegislativeStageFormValues } from '@/schemas/admin'
import { LEGISLATIVE_STAGE_OPTIONS, RESULT_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'

const DEFAULTS: LegislativeStageFormValues = {
  motion_id: '',
  stage: '',
  article_number: '',
  vote_event_id: '',
  result: '',
  date: '',
}

export default function LegislativeStages() {
  const [stages, setStages] = useState<LegislativeStage[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<LegislativeStage | null>(null)
  const [filterMotion, setFilterMotion] = useState('')

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(legislativeStageSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (filterMotion) params.motion_id = filterMotion
    api.get<{ items?: LegislativeStage[] } | LegislativeStage[]>('/legislative-stages/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setStages(res.data)
        else if (res.data.items) setStages(res.data.items)
      })
      .catch(() => setStages([]))
      .finally(() => setLoading(false))
  }, [filterMotion])

  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(stage: LegislativeStage) {
    setEditing(stage)
    reset({
      motion_id: stage.motion_id,
      stage: stage.stage,
      article_number: stage.article_number || '',
      vote_event_id: stage.vote_event_id || '',
      result: stage.result || '',
      date: stage.date || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: LegislativeStageFormValues) => {
    const payload = Object.fromEntries(
      Object.entries(values).flatMap(([k, v]) => {
        if (v === '' || v === undefined || v === null) return []
        return [[k, v]]
      })
    )
    try {
      if (editing) {
        await api.put(`/legislative-stages/${editing.id}`, payload)
      } else {
        await api.post('/legislative-stages/', payload)
      }
      setShowForm(false)
      setLoading(true)
      load()
      toast.success(editing ? 'Etapa legislativa actualizada' : 'Etapa legislativa creada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar esta etapa legislativa?')) return
    try {
      await api.delete(`/legislative-stages/${id}`)
      load()
      toast.success('Etapa legislativa eliminada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al eliminar')
    }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Etapas Legislativas</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nueva Etapa
        </button>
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
        <button
          onClick={() => { setFilterMotion('') }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">Mocion <span className="ml-0.5 text-red-500">*</span></label>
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
              <label className="block text-sm font-medium text-gray-700">Votacion</label>
              <Controller
                name="vote_event_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="vote-events"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar votacion..."
                    error={errors.vote_event_id?.message}
                  />
                )}
              />
            </div>
            <Controller name="stage" control={control} render={({ field }) => (<Field label="Etapa" value={field.value} onChange={field.onChange} required options={LEGISLATIVE_STAGE_OPTIONS} error={errors.stage?.message} />)} />
            <Controller name="article_number" control={control} render={({ field }) => (<Field label="Numero de Articulo" value={field.value} onChange={field.onChange} type="number" error={errors.article_number?.message} />)} />
            <Controller name="result" control={control} render={({ field }) => (<Field label="Resultado" value={field.value} onChange={field.onChange} options={RESULT_OPTIONS} error={errors.result?.message} />)} />
            <Controller name="date" control={control} render={({ field }) => (<Field label="Fecha" value={field.value} onChange={field.onChange} placeholder="YYYY-MM-DD" error={errors.date?.message} />)} />
          </div>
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

      {stages.length === 0 ? (
        <EmptyState title="No hay etapas legislativas" description="Crea la primera etapa legislativa" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Mocion</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Etapa</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Articulo</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Votacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 lg:table-cell">Resultado</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 xl:table-cell">Fecha</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {stages.map((stage) => (
                <tr key={stage.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900 max-w-32 truncate"><ResolvedName entityType="motions" id={stage.motion_id} /></td>
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{enumLabel(LEGISLATIVE_STAGE_OPTIONS, stage.stage)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">{stage.article_number || '-'}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell max-w-32 truncate"><ResolvedName entityType="vote-events" id={stage.vote_event_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 lg:table-cell">{enumLabel(RESULT_OPTIONS, stage.result)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 xl:table-cell">{stage.date || '-'}</td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(stage)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(stage.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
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
