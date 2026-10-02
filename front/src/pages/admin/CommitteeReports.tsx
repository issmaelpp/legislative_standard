import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import { useAuth } from '@/hooks'
import type { CommitteeReport } from '@/types/models'
import { committeeReportSchema, type CommitteeReportFormValues } from '@/schemas/admin'
import { COMMITTEE_REPORT_CLASSIFICATION_OPTIONS, COMMITTEE_REPORT_RECOMMENDATION_OPTIONS } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'

const DEFAULTS: CommitteeReportFormValues = {
  organization_id: '',
  motion_id: '',
  classification: '',
  recommendation: '',
  rapporteur_id: '',
  text: '',
  date_submitted: '',
  deadline_date: '',
  notification_date: '',
  extension_granted: false,
}

function isPastDeadline(dateStr: string | null | undefined): boolean {
  if (!dateStr) return false
  return new Date(dateStr) < new Date()
}

function formatDeadline(dateStr: string | null | undefined) {
  if (!dateStr) return '-'
  const d = new Date(dateStr + 'T00:00:00')
  return d.toLocaleDateString('es-AR')
}

export default function CommitteeReports() {
  const [reports, setReports] = useState<CommitteeReport[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<CommitteeReport | null>(null)
  const [filterMotion, setFilterMotion] = useState('')
  const [filterOrg, setFilterOrg] = useState('')

  useAuth()

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(committeeReportSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (filterMotion) params.motion_id = filterMotion
    if (filterOrg) params.organization_id = filterOrg
    api.get<{ items?: CommitteeReport[] } | CommitteeReport[]>('/committee-reports/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setReports(res.data)
        else if (res.data.items) setReports(res.data.items)
      })
      .catch(() => setReports([]))
      .finally(() => setLoading(false))
  }, [filterMotion, filterOrg])

  useEffect(() => { load() }, [load])

  function openCreate() {
    setEditing(null)
    reset(DEFAULTS)
    setShowForm(true)
  }

  function openEdit(report: CommitteeReport) {
    setEditing(report)
    reset({
      organization_id: report.organization_id,
      motion_id: report.motion_id,
      classification: report.classification || '',
      recommendation: report.recommendation || '',
      rapporteur_id: report.rapporteur_id || '',
      text: report.text || '',
      date_submitted: report.date_submitted || '',
      deadline_date: report.deadline_date || '',
    })
    setShowForm(true)
  }

  const onSubmit = async (values: CommitteeReportFormValues) => {
    const payload = Object.fromEntries(
      Object.entries(values).flatMap(([k, v]) => {
        if (v === '' || v === undefined || v === null) return []
        return [[k, v]]
      })
    )
    try {
      if (editing) {
        await api.put(`/committee-reports/${editing.id}`, payload)
      } else {
        await api.post('/committee-reports/', payload)
      }
      setShowForm(false)
      setLoading(true)
      load()
      toast.success(editing ? 'Informe actualizado' : 'Informe creado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Eliminar este informe?')) return
    try {
      await api.delete(`/committee-reports/${id}`)
      load()
      toast.success('Informe eliminado')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al eliminar')
    }
  }

  function classificationLabel(value: string) {
    const opt = COMMITTEE_REPORT_CLASSIFICATION_OPTIONS.find((o) => o.value === value)
    return opt ? opt.label : value
  }

  function recommendationLabel(value: string) {
    const opt = COMMITTEE_REPORT_RECOMMENDATION_OPTIONS.find((o) => o.value === value)
    return opt ? opt.label : value
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Informes de Comision</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nuevo Informe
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
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Organizacion<span className="ml-0.5 text-red-500">*</span>
              </label>
              <Controller
                name="organization_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="organizations"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar organizacion..."
                    required
                    error={errors.organization_id?.message}
                  />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Mocion<span className="ml-0.5 text-red-500">*</span>
              </label>
              <Controller
                name="motion_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="motions"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar mocion..."
                    required
                    error={errors.motion_id?.message}
                  />
                )}
              />
            </div>
            <Controller name="classification" control={control} render={({ field }) => (<Field label="Clasificacion" value={field.value} onChange={field.onChange} required options={COMMITTEE_REPORT_CLASSIFICATION_OPTIONS} error={errors.classification?.message} />)} />
            <Controller name="recommendation" control={control} render={({ field }) => (<Field label="Recomendacion" value={field.value} onChange={field.onChange} required options={COMMITTEE_REPORT_RECOMMENDATION_OPTIONS} error={errors.recommendation?.message} />)} />
            <div>
              <label className="block text-sm font-medium text-gray-700">Informante</label>
              <Controller
                name="rapporteur_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect
                    entityType="people"
                    value={field.value || null}
                    onChange={(v) => field.onChange(v || '')}
                    placeholder="Buscar persona..."
                    error={errors.rapporteur_id?.message}
                  />
                )}
              />
            </div>
            <Controller name="date_submitted" control={control} render={({ field }) => (<Field label="Fecha de Presentacion" value={field.value} onChange={field.onChange} type="date" error={errors.date_submitted?.message} />)} />
            <Controller name="deadline_date" control={control} render={({ field }) => (<Field label="Fecha Limite" value={field.value} onChange={field.onChange} type="date" error={errors.deadline_date?.message} />)} />
            <Controller name="notification_date" control={control} render={({ field }) => (<Field label="Fecha de Notificacion" value={field.value} onChange={field.onChange} type="date" error={errors.notification_date?.message} />)} />
            <Controller name="extension_granted" control={control} render={({ field }) => (
              <label className="flex items-center gap-2 text-sm text-gray-700 pt-6">
                <input type="checkbox" checked={field.value ?? false} onChange={(e) => field.onChange(e.target.checked)} className="rounded border-gray-300" />
                Prorroga (Art. 28)
              </label>
            )} />
          </div>
          <Controller name="text" control={control} render={({ field }) => (<Field label="Texto" value={field.value} onChange={field.onChange} textarea rows={6} error={errors.text?.message} />)} />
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

      {reports.length === 0 ? (
        <EmptyState title="No hay informes" description="Crea el primer informe de comision" />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Organizacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Mocion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Clasificacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Recomendacion</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 lg:table-cell">Presentado</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 lg:table-cell">Fecha Limite</th>
                <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {reports.map((report) => (
                <tr key={report.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-500"><ResolvedName entityType="organizations" id={report.organization_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell"><ResolvedName entityType="motions" id={report.motion_id} /></td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">{classificationLabel(report.classification)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">{recommendationLabel(report.recommendation)}</td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 lg:table-cell">{formatDeadline(report.date_submitted)}</td>
                  <td className="hidden px-6 py-4 text-sm lg:table-cell">
                    {report.deadline_date ? (
                      <span className={isPastDeadline(report.deadline_date) ? 'inline-flex items-center gap-1 rounded-full bg-red-50 px-2 py-0.5 text-xs font-medium text-red-700' : 'text-gray-500'}>
                        {isPastDeadline(report.deadline_date) && (
                          <span className="h-1.5 w-1.5 rounded-full bg-red-500" />
                        )}
                        {formatDeadline(report.deadline_date)}
                      </span>
                    ) : (
                      <span className="text-gray-400">-</span>
                    )}
                    {(report as any).extension_granted && (
                      <span className="ml-2 inline-flex rounded-full bg-purple-100 px-2 py-0.5 text-xs font-medium text-purple-800">Prorroga</span>
                    )}
                  </td>
                  <td className="px-6 py-4 text-right text-sm">
                    <button onClick={() => openEdit(report)} className="mr-3 font-medium text-gray-900 hover:underline">Editar</button>
                    <button onClick={() => handleDelete(report.id)} className="font-medium text-red-600 hover:underline">Eliminar</button>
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
