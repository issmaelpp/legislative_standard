import { useEffect, useState, useMemo } from 'react'
import api from '@/lib/api'
import { Link } from 'react-router-dom'
import { formatDate } from '@/lib/utils'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import {
  MOTION_CLASSIFICATION_OPTIONS,
  MOTION_WORKFLOW_STATUS_OPTIONS,
  RESULT_OPTIONS,
  enumLabel,
} from '@/lib/options'
import type { Motion } from '@/types'
import { useRequestLoading } from '@/hooks/useRequestLoading'

const CLASSIFICATION_OPTIONS = [
  { value: '', label: 'Todos los tipos' },
  ...MOTION_CLASSIFICATION_OPTIONS,
]

const RESULT_FILTER_OPTIONS = [
  { value: '', label: 'Todos los resultados' },
  ...RESULT_OPTIONS,
]

export default function OrdinanceSearch() {
  const [motions, setMotions] = useState<Motion[]>([])
  const [searchText, setSearchText] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState('')
  const [classification, setClassification] = useState('')
  const [result, setResult] = useState('')
  const [selectedYear, setSelectedYear] = useState<string>('')
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([debouncedSearch, classification, result]))

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchText)
    }, 300)
    return () => clearTimeout(timer)
  }, [searchText])

  useEffect(() => {
    const params: Record<string, string | number> = { limit: 100 }
    if (debouncedSearch) params.q = debouncedSearch
    if (classification) params.classification = classification
    if (result) params.result = result

    api
      .get<{ items?: Motion[] } | Motion[]>('/motions/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) setMotions(res.data)
        else if (res.data.items) setMotions(res.data.items)
      })
      .catch(() => setMotions([]))
      .finally(markLoaded)
  }, [debouncedSearch, classification, result, markLoaded])

  const availableYears = useMemo(() => {
    const years = new Set<string>()
    motions.forEach((m) => {
      if (m.date) {
        const y = m.date.substring(0, 4)
        if (/^\d{4}$/.test(y)) years.add(y)
      }
    })
    return Array.from(years).sort().reverse()
  }, [motions])

  const filteredMotions = useMemo(() => {
    if (!selectedYear) return motions
    return motions.filter((m) => m.date && m.date.startsWith(selectedYear))
  }, [motions, selectedYear])

  const classificationBadge = (cls: string | null | undefined) => {
    return enumLabel(MOTION_CLASSIFICATION_OPTIONS, cls)
  }

  const workflowLabel = (status: string | null | undefined) => {
    return enumLabel(MOTION_WORKFLOW_STATUS_OPTIONS, status)
  }

  const resultLabel = (r: string | null | undefined) => {
    return enumLabel(RESULT_OPTIONS, r, 'Pendiente')
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Ordenanzas</h1>

      <div className="flex flex-wrap gap-3">
        <input
          type="text"
          placeholder="Buscar por texto..."
          value={searchText}
          onChange={(e) => setSearchText(e.target.value)}
          className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500 min-w-[200px]"
        />
        <select
          value={classification}
          onChange={(e) => setClassification(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
        >
          {CLASSIFICATION_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
        <select
          value={result}
          onChange={(e) => setResult(e.target.value)}
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"
        >
          {RESULT_FILTER_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
        </select>
      </div>

      {availableYears.length > 0 && (
        <div>
          <p className="text-sm font-medium text-gray-700 mb-2">Explorar por año</p>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setSelectedYear('')}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                selectedYear === ''
                  ? 'bg-gray-900 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              Todos
            </button>
            {availableYears.map((year) => (
              <button
                key={year}
                onClick={() => setSelectedYear(year)}
                className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                  selectedYear === year
                    ? 'bg-gray-900 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {year}
              </button>
            ))}
          </div>
        </div>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : filteredMotions.length === 0 ? (
        <EmptyState title="No se encontraron ordenanzas" description="Intenta ajustar los filtros de busqueda." />
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Identificador</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Tipo</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Titulo</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">Fecha</th>
                <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">Estado</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Resultado</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">Documento</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {filteredMotions.map((motion) => (
                <tr key={motion.id} className="transition-colors hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm font-mono text-gray-600">
                    {motion.identifier || '-'}
                  </td>
                  <td className="px-6 py-4 text-sm">
                    {motion.classification ? (
                      <span className="inline-flex rounded-full bg-gray-100 px-2 py-0.5 text-xs font-medium text-gray-700">
                        {classificationBadge(motion.classification)}
                      </span>
                    ) : (
                      <span className="text-gray-400">-</span>
                    )}
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <Link to={`/ordenanzas/${motion.slug || motion.id}`} className="font-medium text-gray-900 hover:underline">
                      {motion.text.length > 100 ? motion.text.substring(0, motion.text.indexOf('\n') > 0 ? motion.text.indexOf('\n') : 100) + '...' : motion.text}
                    </Link>
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                    {formatDate(motion.date)}
                  </td>
                  <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">
                    {workflowLabel(motion.workflow_status)}
                  </td>
                  <td className="px-6 py-4 text-sm">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                      motion.result === 'pass' ? 'bg-green-100 text-green-700' :
                      motion.result === 'fail' ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-600'
                    }`}>
                      {resultLabel(motion.result)}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm">
                    {motion.sources.filter((source) => source.kind === 'official_ordinance_pdf' && typeof source.local_url === 'string' && source.local_url.startsWith('/ordenanzas/2026/')).map((source, index) => (
                      <a key={source.local_url as string} href={source.local_url as string} target="_blank" rel="noopener noreferrer" className="block whitespace-nowrap font-medium text-blue-700 hover:underline">
                        {index === 0 ? 'Ver PDF ↗' : 'Otra copia ↗'}
                      </a>
                    ))}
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
