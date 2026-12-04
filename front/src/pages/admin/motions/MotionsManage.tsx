import { useCallback, useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { Motion, DocumentTemplate, TemplateRenderResponse, GeneratedDocument } from '@/types'
import { motionSchema, type MotionFormValues } from '@/schemas/admin'
import { MOTION_CLASSIFICATION_OPTIONS, MOTION_REQUIREMENT_OPTIONS, RESULT_OPTIONS, LEGISLATIVE_STAGE_OPTIONS, VOTE_EVENT_CLASSIFICATION_OPTIONS, DOCUMENT_TEMPLATE_TYPE_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import Field from '@/components/shared/Field'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const DEFAULTS: MotionFormValues = { organization_id: '', text: '', identifier: '', creator_id: '', classification: '', date: '', requirement: '', result: '' }

export default function MotionsManage() {
  const [motions, setMotions] = useState<Motion[]>([])
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Motion | null>(null)
  const [filterOrg, setFilterOrg] = useState('')
  const [filterClassification, setFilterClassification] = useState('')
  const [filterResult, setFilterResult] = useState('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterOrg, filterClassification, filterResult]))
  const [selectedMotion, setSelectedMotion] = useState<Motion | null>(null)
  const [activeTab, setActiveTab] = useState(0)
  const [stages, setStages] = useState<any[]>([])
  const [reports, setReports] = useState<any[]>([])
  const [votes, setVotes] = useState<any[]>([])
  const [relatedLoading, setRelatedLoading] = useState(false)
  const [showDocGenerator, setShowDocGenerator] = useState(false)
  const [templates, setTemplates] = useState<DocumentTemplate[]>([])
  const [selectedTemplateId, setSelectedTemplateId] = useState('')
  const [docLoading, setDocLoading] = useState(false)
  const [renderedDoc, setRenderedDoc] = useState<TemplateRenderResponse | null>(null)
  const [generatedDocs, setGeneratedDocs] = useState<GeneratedDocument[]>([])

  const { control, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm({
    resolver: zodResolver(motionSchema),
    defaultValues: DEFAULTS,
  })

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = { limit: 100 }
      if (filterOrg) params.organization_id = filterOrg
      if (filterClassification) params.classification = filterClassification
      if (filterResult) params.result = filterResult
      const res = await api.get<{ items?: Motion[] }>('/motions/', { params })
      setMotions(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setMotions([]) }
    finally { markLoaded() }
  }, [filterOrg, filterClassification, filterResult, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  useEffect(() => {
    if (!selectedMotion) return
    const mot = selectedMotion
    async function fetchRelated() {
      setRelatedLoading(true)
      setStages([])
      setReports([])
      setVotes([])
      setGeneratedDocs([])
      try {
        if (activeTab === 0) {
          const res = await api.get('/legislative-stages/', { params: { motion_id: mot.id, limit: 50 } })
          setStages(res.data.items || (Array.isArray(res.data) ? res.data : []))
        } else if (activeTab === 1) {
          const res = await api.get('/committee-reports/', { params: { motion_id: mot.id, limit: 50 } })
          setReports(res.data.items || (Array.isArray(res.data) ? res.data : []))
        } else if (activeTab === 2) {
          const res = await api.get('/vote-events/', { params: { motion_id: mot.id, limit: 50 } })
          setVotes(res.data.items || (Array.isArray(res.data) ? res.data : []))
        } else if (activeTab === 3) {
          const res = await api.get('/templates/generated-documents/', { params: { motion_id: mot.id, limit: 50 } })
          setGeneratedDocs(Array.isArray(res.data) ? res.data : [])
        }
      } catch (err: any) {
        toast.error(err.userMessage || 'Error al cargar datos relacionados')
      }
      finally { setRelatedLoading(false) }
    }
    fetchRelated()
  }, [selectedMotion, activeTab])

  function openCreate() { reset(DEFAULTS); setEditing(null); setShowForm(true) }
  function openEdit(m: Motion) {
    reset({
      organization_id: m.organization_id, text: m.text,
      identifier: m.identifier || '', creator_id: m.creator_id || '',
      classification: m.classification || '', date: m.date || '',
      requirement: m.requirement || '', result: m.result || ''
    })
    setEditing(m); setShowForm(true)
  }

  const onSubmit = async (values: MotionFormValues) => {
    const payload = Object.fromEntries(Object.entries(values).flatMap(([k, v]) => (v !== '' && v !== undefined && v !== null) ? [[k, v]] : []))
    try {
      if (editing) await api.put(`/motions/${editing.id}`, payload)
      else await api.post('/motions/', payload)
      setShowForm(false); load()
      toast.success(editing ? 'Mocion actualizada' : 'Mocion creada')
    } catch (err: any) {
      toast.error(err.userMessage || 'Error al guardar')
    }
  }

  async function handleDelete(m: Motion) {
    if (!confirm('Eliminar esta mocion?')) return
    try { await api.delete(`/motions/${m.id}`); load() } catch (err: any) { toast.error(err.userMessage || 'Error al eliminar') }
  }

  async function openDocGenerator() {
    setShowDocGenerator(true)
    setRenderedDoc(null)
    setSelectedTemplateId('')
    try {
      const res = await api.get<DocumentTemplate[]>('/templates/', { params: { is_active: true, limit: 100 } })
      setTemplates(Array.isArray(res.data) ? res.data : [])
    } catch { setTemplates([]) }
  }

  async function handleDocRender() {
    if (!selectedMotion || !selectedTemplateId) return
    setDocLoading(true)
    try {
      const res = await api.post<TemplateRenderResponse>(`/templates/${selectedTemplateId}/render`, {
        motion_id: selectedMotion.id,
      })
      setRenderedDoc(res.data)
    } catch (err: any) { toast.error(err.userMessage || 'Error al renderizar documento') }
    finally { setDocLoading(false) }
  }

  async function handleDocPdf() {
    if (!selectedMotion || !selectedTemplateId) return
    try {
      const res = await api.post(`/templates/${selectedTemplateId}/render-pdf`, { motion_id: selectedMotion.id }, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', 'documento.pdf')
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (err: any) { toast.error(err.userMessage || 'Error al generar PDF') }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Gestion de Mociones</h1>
        <button onClick={openCreate} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">Nueva Mocion</button>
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
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Clasificacion</label>
          <select
            value={filterClassification}
            onChange={(e) => setFilterClassification(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          >
            <option value="">Todas...</option>
            {MOTION_CLASSIFICATION_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Resultado</label>
          <select
            value={filterResult}
            onChange={(e) => setFilterResult(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          >
            <option value="">Todos...</option>
            {RESULT_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <button
          onClick={() => { setFilterOrg(''); setFilterClassification(''); setFilterResult('') }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Limpiar filtros
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">{editing ? 'Editar' : 'Nueva'} Mocion</h2>
            <button type="button" onClick={() => setShowForm(false)} className="text-sm text-gray-500 hover:text-gray-700">Cancelar</button>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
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
            <div>
              <label className="block text-sm font-medium text-gray-700">Creador</label>
              <Controller
                name="creator_id"
                control={control}
                render={({ field }) => (
                  <RelatedEntitySelect entityType="people" value={field.value || null} onChange={(v) => field.onChange(v || '')} placeholder="Buscar persona..." error={errors.creator_id?.message} />
                )}
              />
            </div>
            <Controller name="identifier" control={control} render={({ field }) => (<Field label="Identificador" value={field.value} onChange={field.onChange} error={errors.identifier?.message} />)} />
            <Controller name="classification" control={control} render={({ field }) => (<Field label="Clasificacion" value={field.value} onChange={field.onChange} options={MOTION_CLASSIFICATION_OPTIONS} error={errors.classification?.message} />)} />
            <Controller name="date" control={control} render={({ field }) => (<Field label="Fecha" value={field.value} onChange={field.onChange} type="date" error={errors.date?.message} />)} />
            <Controller name="requirement" control={control} render={({ field }) => (<Field label="Requerimiento" value={field.value} onChange={field.onChange} options={MOTION_REQUIREMENT_OPTIONS} error={errors.requirement?.message} />)} />
            <Controller name="result" control={control} render={({ field }) => (<Field label="Resultado" value={field.value} onChange={field.onChange} options={RESULT_OPTIONS} error={errors.result?.message} />)} />
          </div>
          <Controller name="text" control={control} render={({ field }) => (<Field label="Texto" required value={field.value} onChange={field.onChange} textarea rows={3} error={errors.text?.message} />)} />
          <button type="submit" disabled={isSubmitting}
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
            {isSubmitting ? 'Guardando...' : editing ? 'Actualizar' : 'Crear'}
          </button>
        </form>
      )}

      {motions.length === 0 ? <EmptyState title="Sin mociones" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Texto</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Tipo</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Resultado</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {motions.map((m) => (
                <tr key={m.id} className="hover:bg-gray-50">
                  <td className="max-w-xs truncate px-4 py-3 text-sm font-medium text-gray-900">{m.text}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 sm:table-cell">{enumLabel(MOTION_CLASSIFICATION_OPTIONS, m.classification)}</td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell">{m.result ? enumLabel(RESULT_OPTIONS, m.result) : 'Pendiente'}</td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => openEdit(m)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Editar</button>
                      <button onClick={() => { setSelectedMotion(m); setActiveTab(0) }} className="text-xs font-medium text-green-600 hover:text-green-800">Detalle</button>
                      <button onClick={() => handleDelete(m)} className="text-xs font-medium text-red-600 hover:text-red-800">Eliminar</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selectedMotion && (
        <div className="rounded-lg border border-gray-200 bg-white">
          <div className="border-b border-gray-200 px-4 py-3">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">{selectedMotion.identifier || selectedMotion.text?.slice(0, 80)}</h3>
              <div className="flex items-center gap-2">
                <button onClick={openDocGenerator} className="rounded-md bg-blue-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-blue-700">
                  Generar documento
                </button>
                <button onClick={() => { setSelectedMotion(null); setShowDocGenerator(false) }} className="text-sm text-gray-500 hover:text-gray-700">Cerrar</button>
              </div>
            </div>
          </div>

          {showDocGenerator && (
            <div className="border-b border-gray-200 bg-blue-50 px-4 py-3">
              <div className="flex items-end gap-3">
                <div className="flex-1">
                  <label className="block text-xs font-medium text-gray-700">Seleccionar Plantilla</label>
                  <select
                    value={selectedTemplateId}
                    onChange={(e) => setSelectedTemplateId(e.target.value)}
                    className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-1.5 text-sm shadow-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
                  >
                    <option value="">-- Seleccionar plantilla --</option>
                    {templates.map((t) => (
                      <option key={t.id} value={t.id}>{t.name} ({DOCUMENT_TEMPLATE_TYPE_OPTIONS.find(o => o.value === t.template_type)?.label || t.template_type})</option>
                    ))}
                  </select>
                </div>
                <button onClick={handleDocRender} disabled={!selectedTemplateId || docLoading}
                  className="rounded-md bg-gray-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-gray-800 disabled:opacity-50">
                  {docLoading ? 'Renderizando...' : 'Renderizar'}
                </button>
                <button onClick={handleDocPdf} disabled={!selectedTemplateId || docLoading}
                  className="rounded-md bg-blue-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-blue-700 disabled:opacity-50">
                  PDF
                </button>
                <button onClick={() => { setShowDocGenerator(false); setRenderedDoc(null) }}
                  className="rounded-md border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50">
                  Cancelar
                </button>
              </div>
              {renderedDoc && (
                <div className="mt-3 rounded border border-green-200 bg-green-50 p-3">
                  <p className="text-xs font-medium text-green-800">Documento generado — {renderedDoc.template_name}</p>
                  {renderedDoc.unresolved_placeholders.length > 0 && (
                    <p className="text-xs text-amber-600">Sin resolver: {renderedDoc.unresolved_placeholders.join(', ')}</p>
                  )}
                  <pre className="mt-1 max-h-40 overflow-y-auto whitespace-pre-wrap text-xs text-green-700">{renderedDoc.rendered_content}</pre>
                </div>
              )}
            </div>
          )}
          <div className="border-b border-gray-200">
            <nav className="flex gap-0">
              {['Etapas Legislativas', 'Dictamenes', 'Votaciones', 'Documentos'].map((tab, i) => (
                <button key={i} onClick={() => setActiveTab(i)}
                  className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                    activeTab === i ? 'border-gray-900 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700'
                  }`}>
                  {tab}
                </button>
              ))}
            </nav>
          </div>
          <div className="p-4">
            {relatedLoading ? <LoadingSpinner /> : (
              <>
                {activeTab === 0 && (
                  stages.length === 0 ? <EmptyState title="Sin etapas legislativas" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200">
                        <tr>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Etapa</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Resultado</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Fecha</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-100">
                        {stages.map((s: any) => (
                          <tr key={s.id}>
                            <td className="px-2 py-2 text-sm font-medium">
                              {LEGISLATIVE_STAGE_OPTIONS.find((o) => o.value === s.stage)?.label || s.stage}
                              {s.vote_event_id && <span className="ml-2 text-xs text-gray-400">(<ResolvedName entityType="vote-events" id={s.vote_event_id} />)</span>}
                            </td>
                            <td className="px-2 py-2 text-sm text-gray-500">{enumLabel(RESULT_OPTIONS, s.result)}</td>
                            <td className="px-2 py-2 text-sm text-gray-500">{s.date || '-'}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )
                )}
                {activeTab === 1 && (
                  reports.length === 0 ? <EmptyState title="Sin dictamenes" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200"><tr><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Ponente</th><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Organizacion</th><th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Contenido</th></tr></thead>
                      <tbody className="divide-y divide-gray-100">
                        {reports.map((r: any) => (<tr key={r.id}><td className="px-2 py-2 text-sm"><ResolvedName entityType="people" id={r.rapporteur_id} /></td><td className="px-2 py-2 text-sm"><ResolvedName entityType="organizations" id={r.organization_id} /></td><td className="px-2 py-2 text-sm text-gray-500 truncate max-w-xs">{r.text || r.content || '-'}</td></tr>))}
                      </tbody>
                    </table>
                  )
                )}
                {activeTab === 2 && (
                  votes.length === 0 ? <EmptyState title="Sin votaciones" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200">
                        <tr>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Identificador</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Resultado</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Clasificacion</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Fecha</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-100">
                        {votes.map((v: any) => (
                          <tr key={v.id}>
                            <td className="px-2 py-2 text-sm font-medium">{v.identifier || v.id}</td>
                            <td className="px-2 py-2 text-sm">
                              <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${v.result === 'pass' ? 'bg-green-100 text-green-700' : v.result === 'fail' ? 'bg-red-100 text-red-700' : 'bg-gray-100 text-gray-600'}`}>
                                {v.result ? enumLabel(RESULT_OPTIONS, v.result) : 'Pendiente'}
                              </span>
                            </td>
                            <td className="px-2 py-2 text-sm text-gray-500">{VOTE_EVENT_CLASSIFICATION_OPTIONS.find((o) => o.value === v.classification)?.label || v.classification || '-'}</td>
                            <td className="px-2 py-2 text-sm text-gray-500">{v.start_date ? new Date(v.start_date).toLocaleString('es-AR') : '-'}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )
                )}
                {activeTab === 3 && (
                  generatedDocs.length === 0 ? <EmptyState title="Sin documentos generados" /> : (
                    <table className="w-full">
                      <thead className="border-b border-gray-200">
                        <tr>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Identificador</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Firma</th>
                          <th className="px-2 py-2 text-left text-xs font-medium text-gray-500">Fecha</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-100">
                        {generatedDocs.map((doc) => (
                          <tr key={doc.id}>
                            <td className="px-2 py-2 text-sm font-medium">{doc.document_identifier || doc.id}</td>
                            <td className="px-2 py-2 text-sm">
                              <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                                doc.signature_status === 'countersigned' ? 'bg-green-100 text-green-700'
                                : doc.signature_status === 'signed' ? 'bg-blue-100 text-blue-700'
                                : 'bg-gray-100 text-gray-600'
                              }`}>
                                {doc.signature_status === 'unsigned' ? 'Sin firmar'
                                  : doc.signature_status === 'signed' ? 'Firmada'
                                  : 'Refrendada'}
                              </span>
                            </td>
                            <td className="px-2 py-2 text-sm text-gray-500">{new Date(doc.created_at).toLocaleString('es-AR')}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )
                )}
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
