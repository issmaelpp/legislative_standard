import { useCallback, useEffect, useState } from 'react'
import { toast } from 'sonner'
import api from '@/lib/api'
import type { OfficialCommunication } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const TYPE_LABELS: Record<string, string> = {
  ordinance_transmission: 'Transmision de Ordenanza',
  note_derivation: 'Derivacion de Nota',
  report_request: 'Pedido de Informe',
  other: 'Otra',
}

const STATUS_LABELS: Record<string, string> = {
  draft: 'Borrador',
  sent: 'Enviado',
  received: 'Recibido',
}

const STATUS_COLORS: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-700',
  sent: 'bg-blue-100 text-blue-700',
  received: 'bg-green-100 text-green-700',
}

export default function Communications() {
  const [items, setItems] = useState<OfficialCommunication[]>([])
  const [filterStatus, setFilterStatus] = useState('')
  const [filterType, setFilterType] = useState('')
  const [detail, setDetail] = useState<OfficialCommunication | null>(null)
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterStatus, filterType]))

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number> = { limit: 100 }
      if (filterStatus) params.status = filterStatus
      if (filterType) params.comm_type = filterType
      const res = await api.get<OfficialCommunication[]>('/communications/', { params })
      setItems(Array.isArray(res.data) ? res.data : [])
    } catch { setItems([]) } finally { markLoaded() }
  }, [filterStatus, filterType, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  async function handleMarkSent(id: string) {
    try {
      const res = await api.post<OfficialCommunication>(`/communications/${id}/mark-sent`)
      toast.success('Comunicacion marcada como enviada')
      setDetail(res.data)
      load()
    } catch (err: any) { toast.error(err.userMessage || 'Error') }
  }

  async function handleAcknowledge(id: string) {
    try {
      const res = await api.post<OfficialCommunication>(`/communications/${id}/acknowledge`)
      toast.success('Acuse de recibo registrado')
      setDetail(res.data)
      load()
    } catch (err: any) { toast.error(err.userMessage || 'Error') }
  }

  if (loading && items.length === 0) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Comunicaciones al DEM</h1>
      </div>

      <div className="flex gap-3">
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-2 text-sm"
        >
          <option value="">Todos los tipos</option>
          {Object.entries(TYPE_LABELS).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </select>
        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-2 text-sm"
        >
          <option value="">Todos los estados</option>
          {Object.entries(STATUS_LABELS).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </select>
      </div>

      {items.length === 0 ? <EmptyState title="Sin comunicaciones" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Identificador</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Tipo</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Estado</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Destinatario</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {items.map((c) => (
                <tr key={c.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{c.identifier || c.id}</td>
                  <td className="px-4 py-3 text-sm text-gray-500">{TYPE_LABELS[c.comm_type] || c.comm_type}</td>
                  <td className="px-4 py-3">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[c.status] || ''}`}>
                      {STATUS_LABELS[c.status] || c.status}
                    </span>
                  </td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 md:table-cell">{c.recipient || '-'}</td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => setDetail(c)} className="text-xs font-medium text-green-600 hover:text-green-800">Detalle</button>
                      {c.status === 'draft' && (
                        <button onClick={() => handleMarkSent(c.id)} className="text-xs font-medium text-blue-600 hover:text-blue-800">Enviar</button>
                      )}
                      {c.status === 'sent' && (
                        <button onClick={() => handleAcknowledge(c.id)} className="text-xs font-medium text-purple-600 hover:text-purple-800">Acuse</button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {detail && (
        <div className="rounded-lg border border-gray-200 bg-white">
          <div className="border-b border-gray-200 px-4 py-3">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900">{detail.identifier || detail.id}</h3>
              <button onClick={() => setDetail(null)} className="text-sm text-gray-500 hover:text-gray-700">Cerrar</button>
            </div>
          </div>
          <div className="p-4 space-y-3">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Tipo</dt>
                <dd className="text-sm text-gray-900">{TYPE_LABELS[detail.comm_type] || detail.comm_type}</dd>
              </div>
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Estado</dt>
                <dd><span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_COLORS[detail.status] || ''}`}>{STATUS_LABELS[detail.status] || detail.status}</span></dd>
              </div>
              {detail.recipient && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Destinatario</dt>
                  <dd className="text-sm text-gray-900">{detail.recipient}</dd>
                </div>
              )}
              {detail.sent_at && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Enviado</dt>
                  <dd className="text-sm text-gray-900">{new Date(detail.sent_at).toLocaleString('es-AR')}</dd>
                </div>
              )}
              {detail.received_at && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Recibido</dt>
                  <dd className="text-sm text-gray-900">{new Date(detail.received_at).toLocaleString('es-AR')}</dd>
                </div>
              )}
              {detail.received_by_name && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Recibido por</dt>
                  <dd className="text-sm text-gray-900">{detail.received_by_name}</dd>
                </div>
              )}
              {detail.receipt_reference && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Referencia acuse</dt>
                  <dd className="text-sm text-gray-900">{detail.receipt_reference}</dd>
                </div>
              )}
              {detail.motion_id && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Mocion</dt>
                  <dd className="text-sm"><ResolvedName entityType="motions" id={detail.motion_id} /></dd>
                </div>
              )}
              {detail.citizen_note_id && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Nota</dt>
                  <dd className="text-sm"><ResolvedName entityType="notas" id={detail.citizen_note_id} /></dd>
                </div>
              )}
            </div>
            <div>
              <dt className="text-xs font-medium uppercase text-gray-400">Contenido</dt>
              <dd className="mt-1 whitespace-pre-wrap rounded bg-gray-50 p-3 text-sm text-gray-700">{detail.content}</dd>
            </div>
            {detail.notes && (
              <div>
                <dt className="text-xs font-medium uppercase text-yellow-800">Notas internas</dt>
                <dd className="mt-1 whitespace-pre-wrap rounded bg-yellow-50 p-3 text-sm text-yellow-700">{detail.notes}</dd>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
