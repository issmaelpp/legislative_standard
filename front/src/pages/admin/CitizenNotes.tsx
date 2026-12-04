import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { CitizenNote } from '@/types'
import { CITIZEN_NOTE_STATUS_OPTIONS } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import { useRequestLoading } from '@/hooks/useRequestLoading'

function statusColor(status: string): string {
  switch (status) {
    case 'resolved': case 'completed': return 'bg-green-100 text-green-700'
    case 'rejected': return 'bg-red-100 text-red-700'
    case 'archived': return 'bg-gray-100 text-gray-600'
    case 'received': return 'bg-slate-100 text-slate-700'
    case 'derived_to_dem': return 'bg-purple-100 text-purple-700'
    case 'dispatched': case 'in_voting': case 'in_session': case 'in_committee': return 'bg-amber-100 text-amber-700'
    default: return 'bg-blue-100 text-blue-700'
  }
}

function statusLabel(status: string): string {
  const opt = CITIZEN_NOTE_STATUS_OPTIONS.find(o => o.value === status)
  return opt ? opt.label : status
}

export default function CitizenNotes() {
  const [notes, setNotes] = useState<CitizenNote[]>([])
  const [filterStatus, setFilterStatus] = useState('')
  const [filterTracking, setFilterTracking] = useState('')
  const [filterName, setFilterName] = useState('')
  const [filterUrgent, setFilterUrgent] = useState(false)
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([filterStatus, filterTracking, filterName, filterUrgent]))

  const load = useCallback(async () => {
    try {
      const params: Record<string, string | number | boolean> = { limit: 100 }
      if (filterStatus) params.status = filterStatus
      if (filterTracking) params.tracking_number = filterTracking
      if (filterName) params.citizen_name = filterName
      if (filterUrgent) params.is_urgent = true
      const res = await api.get<{ items?: CitizenNote[] }>('/notas/', { params })
      setNotes(res.data.items || (Array.isArray(res.data) ? res.data : []))
    } catch { setNotes([]) }
    finally { markLoaded() }
  }, [filterStatus, filterTracking, filterName, filterUrgent, markLoaded])

  // eslint-disable-next-line react/set-state-in-effect -- state updates happen after the request settles.
  useEffect(() => { load() }, [load])

  if (loading) return <LoadingSpinner />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Notas Ciudadanas</h1>
        <Link to="/admin/notas/nueva" className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800">
          Nueva Nota
        </Link>
      </div>

      <div className="flex flex-wrap items-end gap-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Estado</label>
          <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500">
            {CITIZEN_NOTE_STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Tracking</label>
          <input type="text" value={filterTracking} onChange={(e) => setFilterTracking(e.target.value)}
            placeholder="NOTA-2026-..."
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500" />
        </div>
        <div className="w-full sm:w-48">
          <label className="block text-sm font-medium text-gray-700">Ciudadano</label>
          <input type="text" value={filterName} onChange={(e) => setFilterName(e.target.value)}
            placeholder="Buscar..."
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500" />
        </div>
        <div className="flex items-center gap-2">
          <input type="checkbox" id="filterUrgent" checked={filterUrgent} onChange={(e) => setFilterUrgent(e.target.checked)}
            className="h-4 w-4 rounded border-gray-300 text-gray-900 focus:ring-gray-500" />
          <label htmlFor="filterUrgent" className="text-sm font-medium text-gray-700">Solo urgentes</label>
        </div>
        <button onClick={() => { setFilterStatus(''); setFilterTracking(''); setFilterName(''); setFilterUrgent(false) }}
          className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50">
          Limpiar filtros
        </button>
      </div>

      {notes.length === 0 ? <EmptyState title="Sin notas ciudadanas" /> : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Tracking</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-gray-500">Ciudadano</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 sm:table-cell">Estado</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 md:table-cell">Urgente</th>
                <th className="hidden px-4 py-3 text-left text-xs font-medium uppercase text-gray-500 lg:table-cell">Recibida</th>
                <th className="px-4 py-3 text-right text-xs font-medium uppercase text-gray-500">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {notes.map((n) => (
                <tr key={n.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">
                    <Link to={`/admin/notas/${n.id}`} className="text-blue-600 hover:text-blue-800">
                      {n.tracking_number}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700">{n.citizen_name}</td>
                  <td className="hidden px-4 py-3 sm:table-cell">
                    <span className={`inline-flex rounded-full px-2 py-1 text-xs font-medium ${statusColor(n.status)}`}>
                      {statusLabel(n.status)}
                    </span>
                  </td>
                  <td className="hidden px-4 py-3 md:table-cell">
                    {n.is_urgent ? <span className="text-red-500 font-bold">⚠</span> : '-'}
                  </td>
                  <td className="hidden px-4 py-3 text-sm text-gray-500 lg:table-cell">
                    {n.received_at ? new Date(n.received_at).toLocaleDateString('es-AR') : '-'}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Link to={`/admin/notas/${n.id}`} className="text-xs font-medium text-blue-600 hover:text-blue-800">
                      Ver
                    </Link>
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
