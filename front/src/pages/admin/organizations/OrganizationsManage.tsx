import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Organization } from '@/types'
import { organizationSchema, type OrganizationFormValues } from '@/schemas/admin'
import { ORG_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import ImageUpload from '@/components/shared/ImageUpload'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: OrganizationFormValues = {
  name: '', classification: '', parent_id: '', area_id: '', founding_date: '',
  dissolution_date: '', image: '', abstract: '', description: ''
}

export default function OrganizationsManage() {
  const [orgs, setOrgs] = useState<Organization[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Organization | null>(null)
  const [searchName, setSearchName] = useState('')
  const [filterClassification, setFilterClassification] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([searchName, filterClassification]))

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(organizationSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = { limit: 100 }
      if (searchName) params.name = searchName
      if (filterClassification) params.classification = filterClassification
      const res = await api.get<{ items?: Organization[] }>('/organizations/', { params })
      setOrgs(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setOrgs([]) }
    finally { markLoaded() }
  }, [filterClassification, markLoaded, searchName])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() { reset(DEFAULTS); setEditing(null); setShowForm(true) }

  function openEdit(org: Organization) {
    reset({
      name: org.name, classification: org.classification || '',
      parent_id: org.parent_id || '', area_id: org.area_id || '',
      founding_date: org.founding_date || '', dissolution_date: org.dissolution_date || '',
      image: org.image || '', abstract: org.abstract || '', description: org.description || ''
    })
    setEditing(org); setShowForm(true)
  }

  async function onSubmit(values: OrganizationFormValues) {
    const payload = Object.fromEntries(Object.entries(values).filter(([, v]) => v !== '' && v !== undefined && v !== null))
    try {
      if (editing) await api.put(`/organizations/${editing.id}`, payload)
      else await api.post('/organizations/', payload)
      toast.success(editing ? 'Organizacion actualizada' : 'Organizacion creada')
      setShowForm(false); reset(DEFAULTS); load()
    } catch (err: any) { toast.error(err.userMessage || 'Error al guardar la organizacion') }
  }

  async function handleDelete(org: Organization) {
    if (!confirm(`Eliminar ${org.name}?`)) return
    try { await api.delete(`/organizations/${org.id}`); load(); toast.success('Organizacion eliminada') } catch (err: any) { toast.error(err.userMessage || 'Error al eliminar') }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Gestion de Organizaciones</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">Nueva Org.</button>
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
        <div className="w-full sm:w-64">
          <label className="block text-sm font-medium text-gray-700">Clasificacion</label>
          <select
            value={filterClassification}
            onChange={(e) => setFilterClassification(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          >
            <option value="">Todas...</option>
            {ORG_CLASSIFICATION_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <button
          onClick={() => { setSearchName(''); setFilterClassification('') }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar' : 'Nueva'} Organizacion</h2>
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
                <Field label="Clasificacion" value={field.value} onChange={field.onChange} options={ORG_CLASSIFICATION_OPTIONS} error={errors.classification?.message} />
              )}
            />
            <div>
              <label className="block text-sm font-medium text-gray-700">Org. Padre</label>
              <Controller
                name="parent_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="organizations"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar organizacion..."
                    error={errors.parent_id?.message}
                  />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Area</label>
              <Controller
                name="area_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="areas"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar area..."
                    error={errors.area_id?.message}
                  />
                )}
              />
            </div>
            <Controller
              name="founding_date"
              control={control}
              render={({ field }) => (
                <Field label="Fundacion" value={field.value} onChange={field.onChange} type="date" error={errors.founding_date?.message} />
              )}
            />
            <Controller
              name="dissolution_date"
              control={control}
              render={({ field }) => (
                <Field label="Disolucion" value={field.value} onChange={field.onChange} type="date" error={errors.dissolution_date?.message} />
              )}
            />
            <Controller
              name="image"
              control={control}
              render={({ field }) => (
                <ImageUpload label="Imagen" value={field.value ?? ''} onChange={field.onChange} error={errors.image?.message} />
              )}
            />
            <Controller
              name="abstract"
              control={control}
              render={({ field }) => (
                <Field label="Resumen" value={field.value} onChange={field.onChange} error={errors.abstract?.message} />
              )}
            />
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

      {orgs.length === 0 ? <EmptyState title="Sin organizaciones" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Nombre</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Tipo</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Fundacion</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {orgs.map((o) => (
                <tr key={o.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{o.name}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell">{enumLabel(ORG_CLASSIFICATION_OPTIONS, o.classification)}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell">{o.founding_date || '-'}</td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => openEdit(o)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Editar</button>
                      <button onClick={() => handleDelete(o)} className="text-xs font-medium text-red-600 hover:text-red-800">Eliminar</button>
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
