import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { DocumentTemplate } from '@/types'
import { DOCUMENT_TEMPLATE_TYPE_OPTIONS } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function typeLabel(type: string): string {
  const opt = DOCUMENT_TEMPLATE_TYPE_OPTIONS.find(o => o.value === type)
  return opt ? opt.label : type
}

function typeColor(type: string): string {
  switch (type) {
    case 'resolution': return 'bg-blue-100 text-blue-700'
    case 'ordinance': return 'bg-green-100 text-green-700'
    case 'communication': return 'bg-yellow-100 text-yellow-700'
    case 'declaration': return 'bg-purple-100 text-purple-700'
    case 'agenda': return 'bg-orange-100 text-orange-700'
    default: return 'bg-gray-100 text-gray-600'
  }
}

export default function DocumentTemplates() {
  const [templates, setTemplates] = useState<DocumentTemplate[]>([])
  const [filterType, setFilterType] = useState('')
  const [filterActive, setFilterActive] = useState(true)
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterType, filterActive]))

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number | boolean> = { limit: 100 }
      if (filterType) params.template_type = filterType
      if (filterActive) params.is_active = true
      const res = await api.get<{ items?: DocumentTemplate[] }>('/templates/', { params })
      setTemplates(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setTemplates([]) }
    finally { markLoaded() }
  }, [filterType, filterActive, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  async function handleDeactivate(template: DocumentTemplate) {
    if (!confirm(`Desactivar plantilla "${template.name}"?`)) return
    try {
      await api.delete(`/templates/${template.id}`)
      toast.success('Plantilla desactivada')
      load()
    } catch (err: any) { toast.error(err.userMessage || 'Error al desactivar') }
  }

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Plantillas de Documentos</h1>
        <Link to="/admin/plantillas/nueva" className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nueva Plantilla
        </Link>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Tipo</label>
          <select value={filterType} onChange={(e) => setFilterType(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500">
            {DOCUMENT_TEMPLATE_TYPE_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <input type="checkbox" id="filterActive" checked={filterActive} onChange={(e) => setFilterActive(e.target.checked)}
            className="h-4 w-4 rounded border-gray-300 text-gray-900 focus:ring-gray-500" />
          <label htmlFor="filterActive" className="text-sm font-medium text-gray-700">Solo activas</label>
        </div>
        <button onClick={() => { setFilterType(''); setFilterActive(true) }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
          Limpiar filtros
        </button>
      </div>

      {templates.length === 0 ? <EmptyState title="Sin plantillas" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Nombre</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Tipo</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Activa</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 lg:table-cell">Creada</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {templates.map((t) => (
                <tr key={t.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">
                    <Link to={`/admin/plantillas/${t.id}`} className="text-blue-600 hover:text-blue-800">{t.name}</Link>
                  </td>
                  <td className="hidden px-4 py-3 sm:table-cell">
                    <span className={`inline-flex rounded-full px-2 py-1 text-xs font-medium ${typeColor(t.template_type)}`}>
                      {typeLabel(t.template_type)}
                    </span>
                  </td>
                  <td className="hidden px-4 py-3 md:table-cell">
                    {t.is_active ? <span className="text-green-600 text-xs font-medium">Si</span> : <span className="text-red-600 text-xs font-medium">No</span>}
                  </td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 lg:table-cell">
                    {new Date(t.created_at).toLocaleDateString('es-AR')}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <Link to={`/admin/plantillas/${t.id}`} className="text-xs font-medium text-blue-600 hover:text-blue-800">Ver</Link>
                      <Link to={`/admin/plantillas/${t.id}/editar`} className="text-xs font-medium text-green-600 hover:text-green-800">Editar</Link>
                      {t.is_active && (
                        <button onClick={() => handleDeactivate(t)} className="text-xs font-medium text-red-600 hover:text-red-800">Desactivar</button>
                      )}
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
