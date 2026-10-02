import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Area } from '@/types'
import { areaSchema, type AreaFormValues } from '@/schemas/admin'
import { AREA_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'

const DEFAULTS: AreaFormValues = { name: '', identifier: '', classification: '', parent_id: '', geometry: '' }

export default function AreasManage() {
  const [areas, setAreas] = useState<Area[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Area | null>(null)
  const [searchName, setSearchName] = useState('')

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(areaSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (searchName) params.name = searchName
    api.get<{ items?: Area[] } | Area[]>('/areas/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setAreas(res.data)
        else if (res.data.items) setAreas(res.data.items)
      })
      .catch(() => setAreas([]))
      .finally(() => setLoading(false))
  }, [searchName])

  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(area: Area) {
    setEditing(area)
    reset({
      name: area.name,
      identifier: area.identifier || '',
      classification: area.classification || '',
      parent_id: area.parent_id || '',
      geometry: area.geometry ? (typeof area.geometry === 'string' ? area.geometry : JSON.stringify(area.geometry)) : '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: AreaFormValues) => {
    const payload = Object.fromEntries(
      Object.entries(values).flatMap(([k, v]) => {
        if (v === '' || v === undefined || v === null) return []
        if (k === 'geometry' && typeof v === 'string') {
          try { return [[k, JSON.parse(v)]] } catch { return [[k, v]] }
        }
        return [[k, v]]
      })
    )
    try {
      if (editing) {
        await api.put(`/areas/${editing.id}`, payload)
      } else {
        await api.post('/areas/', payload)
      }
      setShowForm(false)
      setLoading(true)
      load()
      toast.success(editing ? 'Area actualizada' : 'Area creada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar esta area?')) return
    await api.delete(`/areas/${id}`)
    load()
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Areas</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nueva Area
        </button>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-64">
          <label className="block text-sm font-medium text-gray-700">Buscar</label>
          <input
            type="text"
            value={searchName}
            onChange={(e) => setSearchName(e.target.value)}
            placeholder="Buscar por nombre..."
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          />
        </div>
        {searchName && (
          <button
            onClick={() => { setSearchName('') }}
            className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            Limpiar filtros
          </button>
        )}
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <Controller name="name" control={control} render={({ field }) => (<Field label="Nombre" value={field.value} onChange={field.onChange} required error={errors.name?.message} />)} />
            <Controller name="identifier" control={control} render={({ field }) => (<Field label="Identificador" value={field.value} onChange={field.onChange} error={errors.identifier?.message} />)} />
            <Controller name="classification" control={control} render={({ field }) => (<Field label="Clasificacion" value={field.value} onChange={field.onChange} options={AREA_CLASSIFICATION_OPTIONS} error={errors.classification?.message} />)} />
            <div>
              <label className="block text-sm font-medium text-gray-700">Area Padre</label>
              <Controller
                name="parent_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="areas"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar area padre..."
                    error={errors.parent_id?.message}
                  />
                )}
              />
            </div>
          </div>
          <Controller
            name="geometry"
            control={control}
            render={({ field }) => (
              <div>
                <label className="block text-sm font-medium text-gray-700">Geometria (JSON)</label>
                <textarea
                  value={field.value}
                  onChange={field.onChange}
                  rows={4}
                  placeholder='{"type": "Point", "coordinates": [-58.4, -34.6]}'
                  className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm font-mono shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
                />
                {errors.geometry?.message && <p className="mt-1 text-sm text-red-600">{errors.geometry.message}</p>}
              </div>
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

      {areas.length === 0 ? (
        <EmptyState title="No hay areas" description="Crea la primera area geografica" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Nombre</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Identificador</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Clase</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {areas.map((area) => (
                <tr key={area.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{area.name}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">{area.identifier || '-'}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">{enumLabel(AREA_CLASSIFICATION_OPTIONS, area.classification)}</td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(area)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(area.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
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
