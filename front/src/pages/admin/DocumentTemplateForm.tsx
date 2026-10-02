import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import Field from '@/components/shared/Field'
import { DOCUMENT_TEMPLATE_TYPE_OPTIONS } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import type { DocumentTemplate } from '@/types'

const optionalString = z.string().optional().default('')

const schema = z.object({
  name: z.string().min(1, 'El nombre es obligatorio').max(200),
  description: optionalString,
  template_type: z.string().min(1, 'El tipo es obligatorio'),
  content: z.string().min(1, 'El contenido es obligatorio'),
  is_active: z.boolean().optional().default(true),
})

type FormValues = z.infer<typeof schema>

const DEFAULTS: FormValues = {
  name: '', description: '', template_type: '', content: '', is_active: true,
}

export default function DocumentTemplateForm() {
  const navigate = useNavigate()
  const { id } = useParams<{ id: string }>()
  const [initialLoad, setInitialLoad] = useState(id ? true : false)

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(schema),
    defaultValues: DEFAULTS,
  })

  useEffect(() => {
    if (!id) return
    async function loadTemplate() {
      try {
        const res = await api.get<DocumentTemplate>(`/templates/${id}`)
        const t = res.data
        reset({
          name: t.name,
          description: t.description || '',
          template_type: t.template_type,
          content: t.content,
          is_active: t.is_active,
        })
      } catch (err: any) { toast.error(err.userMessage || 'Error al cargar la plantilla') }
      finally { setInitialLoad(false) }
    }
    loadTemplate()
  }, [id, reset])

  const onSubmit = async (values: FormValues) => {
    const payload = Object.fromEntries(
      Object.entries(values).filter(([_, v]) => v !== '' && v !== undefined && v !== null)
    )
    try {
      if (id) {
        await api.put(`/templates/${id}`, payload)
        toast.success('Plantilla actualizada')
      } else {
        await api.post('/templates/', payload)
        toast.success('Plantilla creada')
      }
      navigate('/admin/plantillas')
    } catch (err: any) { toast.error(err.userMessage || 'Error al guardar la plantilla') }
  }

  if (initialLoad) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">{id ? 'Editar Plantilla' : 'Nueva Plantilla'}</h1>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <Controller name="name" control={control}
            render={({ field }) => (<Field label="Nombre" required value={field.value} onChange={field.onChange} error={errors.name?.message} />)} />
          <Controller name="template_type" control={control}
            render={({ field }) => (<Field label="Tipo" required value={field.value} onChange={field.onChange} options={DOCUMENT_TEMPLATE_TYPE_OPTIONS.filter(o => o.value !== '')} error={errors.template_type?.message} />)} />
          <Controller name="description" control={control}
            render={({ field }) => (<Field label="Descripcion" value={field.value} onChange={field.onChange} textarea rows={2} error={errors.description?.message} />)} />
          <Controller name="is_active" control={control}
            render={({ field }) => (
              <div className="flex items-center gap-2 pt-6">
                <input type="checkbox" id="isActive" checked={field.value} onChange={(e) => field.onChange(e.target.checked)}
                  className="h-4 w-4 rounded border-gray-300 text-gray-900 focus:ring-gray-500" />
                <label htmlFor="isActive" className="text-sm font-medium text-gray-700">Activa</label>
              </div>
            )} />
        </div>
        <Controller name="content" control={control}
          render={({ field }) => (
            <div>
              <label className="block text-sm font-medium text-gray-700">Contenido <span className="text-red-500">*</span></label>
              <details className="mb-1">
                <summary className="cursor-pointer text-xs font-medium text-blue-600 hover:text-blue-800">Placeholders disponibles</summary>
                <div className="mt-1 rounded border border-blue-200 bg-blue-50 p-2 text-xs text-blue-800">
                  <p className="font-semibold">Notas:</p>
                  <code>{"{{citizen_name}}"} {"{{tracking_number}}"} {"{{note_text}}"} {"{{resolution_text}}"} {"{{resolution_date}}"} {"{{derived_area}}"} {"{{derived_date}}"} {"{{received_at}}"} {"{{status_label}}"}</code>
                  <p className="mt-1 font-semibold">Mociones:</p>
                  <code>{"{{motion_identifier}}"} {"{{motion_type_label}}"} {"{{motion_text}}"} {"{{motion_date}}"} {"{{motion_result_label}}"} {"{{author_name}}"} {"{{requirement_label}}"}</code>
                  <p className="mt-1 font-semibold">Institucionales:</p>
                  <code>{"{{council_name}}"} {"{{president_name}}"} {"{{secretary_name}}"} {"{{today}}"} {"{{year}}"}</code>
                </div>
              </details>
              <Field label="" required value={field.value} onChange={field.onChange} textarea rows={15} error={errors.content?.message} />
            </div>
          )} />

        <div className="flex gap-3">
          <button type="submit" disabled={isSubmitting}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
            {isSubmitting ? 'Guardando...' : id ? 'Actualizar' : 'Crear'}
          </button>
          <button type="button" onClick={() => navigate('/admin/plantillas')}
            className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
            Cancelar
          </button>
        </div>
      </form>
    </div>
  )
}
