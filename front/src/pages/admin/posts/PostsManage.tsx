import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Post } from '@/types'
import { postSchema, type PostFormValues } from '@/schemas/admin'
import { ROLE_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'

const DEFAULTS: PostFormValues = { label: '', other_label: '', role: '', organization_id: '', area_id: '', start_date: '', end_date: '' }

export default function PostsManage() {
  const [posts, setPosts] = useState<Post[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Post | null>(null)
  const [filterOrg, setFilterOrg] = useState('')

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(postSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (filterOrg) params.organization_id = filterOrg
    api.get<{ items?: Post[] } | Post[]>('/posts/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setPosts(res.data)
        else if (res.data.items) setPosts(res.data.items)
      })
      .catch(() => setPosts([]))
      .finally(() => setLoading(false))
  }, [filterOrg])

  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(post: Post) {
    setEditing(post)
    reset({
      label: post.label,
      other_label: post.other_label || '',
      role: post.role || '',
      organization_id: post.organization_id,
      area_id: post.area_id || '',
      start_date: post.start_date || '',
      end_date: post.end_date || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: PostFormValues) => {
    const payload = Object.fromEntries(Object.entries(values).flatMap(([k, v]) => (v !== '' && v !== undefined && v !== null) ? [[k, v]] : []))
    try {
      if (editing) {
        await api.put(`/posts/${editing.id}`, payload)
      } else {
        await api.post('/posts/', payload)
      }
      setShowForm(false)
      setLoading(true)
      load()
      toast.success(editing ? 'Cargo actualizado' : 'Cargo creado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar este cargo?')) return
    await api.delete(`/posts/${id}`)
    load()
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Cargos</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nuevo Cargo
        </button>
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
        <button
          onClick={() => { setFilterOrg('') }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <Controller name="label" control={control} render={({ field }) => (<Field label="Etiqueta" value={field.value} onChange={field.onChange} required error={errors.label?.message} />)} />
            <Controller name="other_label" control={control} render={({ field }) => (<Field label="Etiqueta Alt." value={field.value} onChange={field.onChange} error={errors.other_label?.message} />)} />
            <Controller name="role" control={control} render={({ field }) => (<Field label="Rol" value={field.value} onChange={field.onChange} options={ROLE_OPTIONS} error={errors.role?.message} />)} />
            <div>
              <label className="block text-sm font-medium text-gray-700">Organizacion <span className="text-red-500">*</span></label>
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
            <Controller name="start_date" control={control} render={({ field }) => (<Field label="Fecha Inicio" value={field.value} onChange={field.onChange} type="date" error={errors.start_date?.message} />)} />
            <Controller name="end_date" control={control} render={({ field }) => (<Field label="Fecha Fin" value={field.value} onChange={field.onChange} type="date" error={errors.end_date?.message} />)} />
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

      {posts.length === 0 ? (
        <EmptyState title="No hay cargos" description="Crea el primer cargo" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Cargo</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Rol</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Org.</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {posts.map((post) => (
                <tr key={post.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{post.label}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">{enumLabel(ROLE_OPTIONS, post.role)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell"><ResolvedName entityType="organizations" id={post.organization_id} /></td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(post)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(post.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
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
