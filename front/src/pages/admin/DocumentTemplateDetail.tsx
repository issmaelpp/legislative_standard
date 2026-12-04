import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { DocumentTemplate, TemplateRenderResponse } from '@/types'
import { DOCUMENT_TEMPLATE_TYPE_OPTIONS } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import RelatedEntitySelect from '@/components/shared/RelatedEntitySelect'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function typeLabel(type: string): string {
  const opt = DOCUMENT_TEMPLATE_TYPE_OPTIONS.find(o => o.value === type)
  return opt ? opt.label : type
}

type SourceType = 'note' | 'motion'

export default function DocumentTemplateDetail() {
  const { id } = useParams<{ id: string }>()
  const [template, setTemplate] = useState<DocumentTemplate | null>(null)
  const { loading, markLoaded } = useRequestLoading(id ?? null)
  const [showRender, setShowRender] = useState(false)
  const [sourceType, setSourceType] = useState<SourceType>('note')
  const [selectedNoteId, setSelectedNoteId] = useState<string | null>(null)
  const [selectedMotionId, setSelectedMotionId] = useState<string | null>(null)
  const [rendered, setRendered] = useState<TemplateRenderResponse | null>(null)
  const [rendering, setRendering] = useState(false)

  useEffect(() => {
    if (!id) return
    api.get<DocumentTemplate>(`/templates/${id}`)
      .then((res) => setTemplate(res.data))
      .catch(() => { toast.error('Plantilla no encontrada'); setTemplate(null) })
      .finally(markLoaded)
  }, [id, markLoaded])

  async function handleRender() {
    if (!template) return
    const body: Record<string, string> = {}
    if (sourceType === 'note' && selectedNoteId) body.citizen_note_id = selectedNoteId
    else if (sourceType === 'motion' && selectedMotionId) body.motion_id = selectedMotionId
    else { toast.error('Selecciona un origen'); return }

    setRendering(true)
    try {
      const res = await api.post<TemplateRenderResponse>(`/templates/${template.id}/render`, body)
      setRendered(res.data)
    } catch (err: any) { toast.error(err.userMessage || 'Error al renderizar') }
    finally { setRendering(false) }
  }

  async function handleDownloadPdf() {
    if (!template) return
    const body: Record<string, string> = {}
    if (sourceType === 'note' && selectedNoteId) body.citizen_note_id = selectedNoteId
    else if (sourceType === 'motion' && selectedMotionId) body.motion_id = selectedMotionId
    else { toast.error('Selecciona un origen'); return }

    try {
      const res = await api.post(`/templates/${template.id}/render-pdf`, body, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `documento.pdf`)
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (err: any) { toast.error(err.userMessage || 'Error al generar PDF') }
  }

  function highlightPlaceholders(content: string) {
    return content.replace(/\{\{(\w+)\}\}/g, '<mark class="bg-yellow-100 text-yellow-800 px-1 rounded">$&</mark>')
  }

  if (loading) return <LoadingSpinner />
  if (!template) {
    return (
      <div className="rounded-lg border border-gray-200 p-8 text-center">
        <p className="text-gray-500">Plantilla no encontrada</p>
        <Link to="/admin/plantillas" className="mt-2 inline-block text-sm text-blue-600 hover:text-blue-800">&larr; Volver a Plantillas</Link>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/admin/plantillas" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Plantillas</Link>
          <h1 className="text-2xl font-bold text-gray-900">{template.name}</h1>
        </div>
        <div className="flex items-center gap-3">
          {template.is_active
            ? <span className="rounded-full bg-green-100 px-3 py-1 text-sm font-medium text-green-700">Activa</span>
            : <span className="rounded-full bg-red-100 px-3 py-1 text-sm font-medium text-red-700">Inactiva</span>
          }
          <span className="rounded-full bg-gray-100 px-3 py-1 text-sm font-medium text-gray-700">{typeLabel(template.template_type)}</span>
          <Link to={`/admin/plantillas/${template.id}/editar`} className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
            Editar
          </Link>
        </div>
      </div>

      {template.description && (
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <p className="text-sm text-gray-600">{template.description}</p>
        </div>
      )}

      <div className="rounded-lg border border-gray-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-gray-900">Contenido de la Plantilla</h2>
        <div className="mt-3 rounded-md bg-gray-50 p-4">
          <pre className="whitespace-pre-wrap text-sm text-gray-700" dangerouslySetInnerHTML={{ __html: highlightPlaceholders(template.content) }} />
        </div>
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">Renderizar Documento</h2>
          {!showRender && (
            <button onClick={() => setShowRender(true)}
              className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
              Renderizar
            </button>
          )}
        </div>

        {showRender && (
          <div className="mt-4 space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Origen</label>
              <div className="mt-1 flex gap-4">
                <label className="flex items-center gap-2 text-sm">
                  <input type="radio" name="sourceType" value="note" checked={sourceType === 'note'}
                    onChange={() => { setSourceType('note'); setSelectedMotionId(null) }}
                    className="h-4 w-4 text-gray-900 focus:ring-gray-500" />
                  Nota Ciudadana
                </label>
                <label className="flex items-center gap-2 text-sm">
                  <input type="radio" name="sourceType" value="motion" checked={sourceType === 'motion'}
                    onChange={() => { setSourceType('motion'); setSelectedNoteId(null) }}
                    className="h-4 w-4 text-gray-900 focus:ring-gray-500" />
                  Mocion
                </label>
              </div>
            </div>

            {sourceType === 'note' ? (
              <div>
                <label className="block text-sm font-medium text-gray-700">Seleccionar Nota Ciudadana</label>
                <RelatedEntitySelect
                  entityType="notas"
                  value={selectedNoteId}
                  onChange={(v) => setSelectedNoteId(v)}
                  placeholder="Buscar nota por tracking..."
                />
              </div>
            ) : (
              <div>
                <label className="block text-sm font-medium text-gray-700">Seleccionar Mocion</label>
                <RelatedEntitySelect
                  entityType="motions"
                  value={selectedMotionId}
                  onChange={(v) => setSelectedMotionId(v)}
                  placeholder="Buscar mocion..."
                />
              </div>
            )}
            <div className="flex gap-2">
              <button onClick={handleRender} disabled={rendering}
                className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50">
                {rendering ? 'Renderizando...' : 'Renderizar'}
              </button>
              <button onClick={handleDownloadPdf} disabled={rendering}
                className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
                title="Descargar PDF">
                Descargar PDF
              </button>
              <button onClick={() => { setShowRender(false); setRendered(null); setSelectedNoteId(null); setSelectedMotionId(null) }}
                className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
                Cancelar
              </button>
            </div>
          </div>
        )}

        {rendered && (
          <div className="mt-4 rounded-lg border border-green-200 bg-green-50 p-6">
            <h3 className="text-md font-semibold text-green-800">
              Resultado — {rendered.template_name}
              {rendered.source_type === 'note' && <> — Nota: {rendered.citizen_note_tracking}</>}
              {rendered.source_type === 'motion' && <> — Mocion: {rendered.motion_identifier}</>}
            </h3>
            {rendered.unresolved_placeholders.length > 0 && (
              <p className="mt-1 text-xs text-amber-600">
                Placeholders sin resolver: {rendered.unresolved_placeholders.join(', ')}
              </p>
            )}
            <pre className="mt-3 whitespace-pre-wrap text-sm text-green-700">{rendered.rendered_content}</pre>
          </div>
        )}
      </div>
    </div>
  )
}
