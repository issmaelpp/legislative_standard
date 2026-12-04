import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Person } from '@/types'
import { personSchema, type PersonFormValues } from '@/schemas/admin'
import { GENDER_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import ImageUpload from '@/components/shared/ImageUpload'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: PersonFormValues = {
  name: '', email: '', given_name: '', family_name: '', gender: '', birth_date: '',
  pronouns: '', image: '', summary: '', biography: ''
}

export default function PeopleManage() {
  const [people, setPeople] = useState<Person[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Person | null>(null)
  const [searchName, setSearchName] = useState('')
  const { loading, markLoaded } = useRequestLoading(searchName)

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(personSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = { limit: 100 }
      if (searchName) params.name = searchName
      const res = await api.get<{ items?: Person[] }>('/people/', { params })
      setPeople(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setPeople([]) }
    finally { markLoaded() }
  }, [markLoaded, searchName])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  function openCreate() {
    reset(DEFAULTS)
    setEditing(null)
    setShowForm(true)
  }

  function openEdit(person: Person) {
    reset({
      name: person.name,
      email: person.email || '',
      given_name: person.given_name || '',
      family_name: person.family_name || '',
      gender: person.gender || '',
      birth_date: person.birth_date || '',
      pronouns: person.pronouns || '',
      image: person.image || '',
      summary: person.summary || '',
      biography: person.biography || '',
    })
    setEditing(person)
    setShowForm(true)
  }

  async function onSubmit(values: PersonFormValues) {
    const payload = Object.fromEntries(Object.entries(values).filter(([, v]) => v !== '' && v !== undefined && v !== null))
    try {
      if (editing) {
        await api.put(`/people/${editing.id}`, payload)
      } else {
        await api.post('/people/', payload)
      }
      toast.success(editing ? 'Persona actualizada' : 'Persona creada')
      setShowForm(false)
      reset(DEFAULTS)
      load()
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar la persona')
    }
  }

  async function handleDelete(person: Person) {
    if (!confirm(`Eliminar a ${person.name}?`)) return
    try { await api.delete(`/people/${person.id}`); load(); toast.success('Persona eliminada') } catch (err: any) { toast.error(err.userMessage || 'Error al eliminar') }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Gestion de Personas</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nueva Persona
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
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar Persona' : 'Nueva Persona'}</h2>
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
              name="email"
              control={control}
              render={({ field }) => (
                <Field label="Email" value={field.value} onChange={field.onChange} error={errors.email?.message} />
              )}
            />
            <Controller
              name="given_name"
              control={control}
              render={({ field }) => (
                <Field label="Nombre" value={field.value} onChange={field.onChange} error={errors.given_name?.message} />
              )}
            />
            <Controller
              name="family_name"
              control={control}
              render={({ field }) => (
                <Field label="Apellido" value={field.value} onChange={field.onChange} error={errors.family_name?.message} />
              )}
            />
            <Controller
              name="gender"
              control={control}
              render={({ field }) => (
                <Field label="Genero" value={field.value} onChange={field.onChange} options={GENDER_OPTIONS} error={errors.gender?.message} />
              )}
            />
            <Controller
              name="birth_date"
              control={control}
              render={({ field }) => (
                <Field label="Fecha Nacimiento" value={field.value} onChange={field.onChange} type="date" error={errors.birth_date?.message} />
              )}
            />
            <Controller
              name="pronouns"
              control={control}
              render={({ field }) => (
                <Field label="Pronombres" value={field.value} onChange={field.onChange} error={errors.pronouns?.message} />
              )}
            />
            <Controller
              name="image"
              control={control}
              render={({ field }) => (
                <ImageUpload label="Imagen" value={field.value ?? ''} onChange={field.onChange} error={errors.image?.message} />
              )}
            />
          </div>
          <Controller
            name="summary"
            control={control}
            render={({ field }) => (
              <Field label="Resumen" value={field.value} onChange={field.onChange} textarea rows={2} error={errors.summary?.message} />
            )}
          />
          <Controller
            name="biography"
            control={control}
            render={({ field }) => (
              <Field label="Biografia" value={field.value} onChange={field.onChange} textarea rows={3} error={errors.biography?.message} />
            )}
          />
          <button type="submit" disabled={isSubmitting}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
            {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
          </button>
        </form>
      )}

      {people.length === 0 ? (
        <EmptyState title="Sin personas" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Nombre</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Email</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Genero</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {people.map((p) => (
                <tr key={p.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{p.name}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell">{p.email || '-'}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell">{enumLabel(GENDER_OPTIONS, p.gender)}</td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => openEdit(p)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Editar</button>
                      <button onClick={() => handleDelete(p)} className="text-xs font-medium text-red-600 hover:text-red-800">Eliminar</button>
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
