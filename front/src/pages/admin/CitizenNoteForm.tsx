import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import type { CitizenNote } from '@/types'

const optionalString = z.string().optional().default('')
const fkField = z.string().optional().default('')

const schema = z.object({
  citizen_name: z.string().min(1, 'El nombre es obligatorio').max(200),
  text: z.string().min(1, 'El contenido es obligatorio').max(10000),
  citizen_phone: optionalString,
  citizen_document: optionalString,
  delivered_by_name: optionalString,
  is_urgent: z.boolean().optional().default(false),
  received_at: optionalString,
  received_by_id: fkField,
  organization_id: z.string().min(1, 'La organizacion es obligatoria'),
})

type FormValues = z.infer<typeof schema>

const DEFAULTS: FormValues = {
  citizen_name: '', text: '', citizen_phone: '', citizen_document: '',
  delivered_by_name: '', is_urgent: false, received_at: '',
  received_by_id: '', organization_id: '',
}

export default function CitizenNoteForm() {
  const navigate = useNavigate()
  const { id } = useParams<{ id: string }>()
  const [loading, setLoading] = useState(false)
  const [initialLoad, setInitialLoad] = useState(id ? true : false)

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(schema),
    defaultValues: DEFAULTS,
  })

  useEffect(() => {
    if (!id) return
    async function loadNote() {
      try {
        const res = await api.get<CitizenNote>(`/notas/${id}`)
        const n = res.data
        reset({
          citizen_name: n.citizen_name,
          text: n.text,
          citizen_phone: n.citizen_phone || '',
          citizen_document: n.citizen_document || '',
          delivered_by_name: n.delivered_by_name || '',
          is_urgent: n.is_urgent,
          received_at: n.received_at || '',
          received_by_id: n.received_by_id || '',
          organization_id: n.organization_id,
        })
      } catch (err: any) { toast.error(err.userMessage || 'Error al cargar la nota') }
      finally { setInitialLoad(false) }
    }
    loadNote()
  }, [id, reset])

  const onSubmit = async (values: FormValues) => {
    setLoading(true)
    const payload = Object.fromEntries(
      Object.entries(values).filter(([_, v]) => v !== '' && v !== undefined && v !== null)
    )
    try {
      if (id) {
        await api.put(`/notas/${id}`, payload)
        toast.success('Nota actualizada')
      } else {
        await api.post('/notas/', payload)
        toast.success('Nota creada')
      }
      navigate('/admin/notas')
    } catch (err: any) { toast.error(err.userMessage || 'Error al guardar la nota') }
    finally { setLoading(false) }
  }

  if (initialLoad) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">{id ? 'Editar Nota' : 'Nueva Nota Ciudadana'}</h1>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <Controller name="citizen_name" control={control}
            render={({ field }) => (<Field label="Nombre del Ciudadano" required value={field.value} onChange={field.onChange} error={errors.citizen_name?.message} />)} />
          <Controller name="citizen_phone" control={control}
            render={({ field }) => (<Field label="Telefono" value={field.value} onChange={field.onChange} error={errors.citizen_phone?.message} />)} />
          <Controller name="citizen_document" control={control}
            render={({ field }) => (<Field label="DNI / Documento" value={field.value} onChange={field.onChange} error={errors.citizen_document?.message} />)} />
          <Controller name="delivered_by_name" control={control}
            render={({ field }) => (<Field label="Entregado por" value={field.value} onChange={field.onChange} error={errors.delivered_by_name?.message} />)} />
          <Controller name="received_at" control={control}
            render={({ field }) => (<Field label="Fecha de Recepcion" type="datetime-local" value={field.value} onChange={field.onChange} error={errors.received_at?.message} />)} />
          <Controller name="organization_id" control={control}
            render={({ field }) => (
              <div>
                <label className="block text-sm font-medium text-gray-700">Organizacion <span className="text-red-500">*</span></label>
                <RelatedEntitySelect entityType="organizations" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar organizacion..." error={errors.organization_id?.message} />
              </div>
            )} />
          <Controller name="received_by_id" control={control}
            render={({ field }) => (
              <div>
                <label className="block text-sm font-medium text-gray-700">Recibida por</label>
                <RelatedEntitySelect entityType="people" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar empleado..." error={errors.received_by_id?.message} />
              </div>
            )} />
          <Controller name="is_urgent" control={control}
            render={({ field }) => (
              <div className="flex items-center gap-2 pt-6">
                <input type="checkbox" id="isUrgent" checked={field.value} onChange={(e) => field.onChange(e.target.checked)}
                  className="h-4 w-4 rounded border-gray-300 text-gray-900 focus:ring-gray-500" />
                <label htmlFor="isUrgent" className="text-sm font-medium text-gray-700">Caso Urgente</label>
              </div>
            )} />
        </div>
        <Controller name="text" control={control}
          render={({ field }) => (<Field label="Contenido de la Nota" required value={field.value} onChange={field.onChange} textarea rows={6} error={errors.text?.message} />)} />

        <div className="flex gap-3">
          <button type="submit" disabled={isSubmitting || loading}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
            {isSubmitting || loading ? 'Guardando...' : id ? 'Actualizar' : 'Crear'}
          </button>
          <button type="button" onClick={() => navigate('/admin/notas')}
            className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
            Cancelar
          </button>
        </div>
      </form>
    </div>
  )
}
