import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Membership } from '@/types'
import { membershipSchema, type MembershipFormValues } from '@/schemas/admin'
import { ROLE_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Pagination from '@/components/shared/Pagination'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: MembershipFormValues = { person_id: '', organization_id: '', label: '', role: '', post_id: '', on_behalf_of_id: '', area_id: '', start_date: '', end_date: '' }

export default function MembershipsManage() {
  const [memberships, setMemberships] = useState<Membership[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Membership | null>(null)
  const [filterPerson, setFilterPerson] = useState('')
  const [filterOrg, setFilterOrg] = useState('')
  const [page, setPage] = useState(1)
  const [limit, setLimit] = useState(25)
  const [hasMore, setHasMore] = useState(true)
  const { loading, markLoaded, markLoading } = useRequestLoading(JSON.stringify([filterPerson, filterOrg, page, limit]))

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(membershipSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = {
        offset: (page - 1) * limit,
        limit: limit + 1,
      }
      if (filterPerson) params.person_id = filterPerson
      if (filterOrg) params.organization_id = filterOrg
      const res = await api.get<{ items?: Membership[] } | Membership[]>('/memberships/', { params })
      const data = Array.isArray(res.data) ? res.data : (res.data.items || [])
      setHasMore(data.length > limit)
      setMemberships(data.slice(0, limit))
    } catch {
      setMemberships([])
      setHasMore(false)
    } finally {
      markLoaded()
    }
  }, [filterPerson, filterOrg, page, limit, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(m: Membership) {
    setEditing(m)
    reset({
      person_id: m.person_id,
      organization_id: m.organization_id,
      label: m.label || '',
      role: m.role || '',
      post_id: m.post_id || '',
      on_behalf_of_id: m.on_behalf_of_id || '',
      area_id: m.area_id || '',
      start_date: m.start_date || '',
      end_date: m.end_date || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: MembershipFormValues) => {
    const payload = Object.fromEntries(Object.entries(values).flatMap(([k, v]) => (v !== '' && v !== undefined && v !== null) ? [[k, v]] : []))
    try {
      if (editing) {
        await api.put(`/memberships/${editing.id}`, payload)
      } else {
        await api.post('/memberships/', payload)
      }
      setShowForm(false)
      markLoading()
      load()
      toast.success(editing ? 'Membresia actualizada' : 'Membresia creada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar esta membresia?')) return
    await api.delete(`/memberships/${id}`)
    load()
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Membresias</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nueva Membresia
        </button>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Persona</label>
          <RelatedEntitySelect
            entityType="people"
            value={filterPerson || null}
            onChange={(v) => { setFilterPerson(v || ''); setPage(1) }}
            placeholder="Todas..."
          />
        </div>
        <div className="w-full sm:w-auto sm:flex-1 sm:min-w-[240px]">
          <label className="block text-sm font-medium text-gray-700">Organizacion</label>
          <RelatedEntitySelect
            entityType="organizations"
            value={filterOrg || null}
            onChange={(v) => { setFilterOrg(v || ''); setPage(1) }}
            placeholder="Todas..."
          />
        </div>
        <button
          onClick={() => { setFilterPerson(''); setFilterOrg(''); setPage(1) }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">Persona <span className="text-red-500">*</span></label>
              <Controller
                name="person_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="people" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar persona..." error={errors.person_id?.message} />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Organizacion <span className="text-red-500">*</span></label>
              <Controller
                name="organization_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="organizations" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar organizacion..." error={errors.organization_id?.message} />
                )}
              />
            </div>
            <Controller name="label" control={control} render={({ field }) => (<Field label="Etiqueta" value={field.value} onChange={field.onChange} error={errors.label?.message} />)} />
            <Controller name="role" control={control} render={({ field }) => (<Field label="Rol" value={field.value} onChange={field.onChange} options={ROLE_OPTIONS} error={errors.role?.message} />)} />
            <div>
              <label className="block text-sm font-medium text-gray-700">Cargo</label>
              <Controller
                name="post_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="posts" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar cargo..." error={errors.post_id?.message} />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">En representacion de</label>
              <Controller
                name="on_behalf_of_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="organizations" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar organizacion..." error={errors.on_behalf_of_id?.message} />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Area</label>
              <Controller
                name="area_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="areas" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar area..." error={errors.area_id?.message} />
                )}
              />
            </div>
            <Controller name="start_date" control={control} render={({ field }) => (<Field label="Fecha Inicio" value={field.value} onChange={field.onChange} type="date" error={errors.start_date?.message} />)} />
            <Controller name="end_date" control={control} render={({ field }) => (<Field label="Fecha Fin" value={field.value} onChange={field.onChange} type="date" error={errors.end_date?.message} />)} />
          </div>
          <div className="flex gap-2">
            <button type="submit" disabled={isSubmitting} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
              {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
            </button>
            <button type="button" onClick={() => setShowForm(false)} className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">Cancelar</button>
          </div>
        </form>
      )}

      {memberships.length === 0 ? (
        <EmptyState title="No hay membresias" description="Crea la primera membresia" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Persona</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Organizacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Rol</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {memberships.map((m) => (
                <tr key={m.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900"><ResolvedName entityType="people" id={m.person_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell"><ResolvedName entityType="organizations" id={m.organization_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">{enumLabel(ROLE_OPTIONS, m.role)}</td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(m)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(m.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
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
