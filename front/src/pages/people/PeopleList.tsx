import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Person } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import PersonPhoto from '@/components/shared/PersonPhoto'
import { GENDER_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function PeopleList() {
  const [people, setPeople] = useState<Person[]>([])
  const [search, setSearch] = useState('')
  const [offset, setOffset] = useState(0)
  const [total, setTotal] = useState(0)
  const limit = 20
  const { loading, markLoaded } = useRequestLoading(JSON.stringify([search, offset, limit]))

  useEffect(() => {
    const params: Record<string, string | number> = { offset, limit }
    if (search) params.name = search

    api
      .get<{ items?: Person[] } | Person[]>('/people/', { params })
      .then((res) => {
        if (Array.isArray(res.data)) {
          setPeople(res.data)
          setTotal(res.data.length)
        } else if (res.data.items) {
          setPeople(res.data.items)
          setTotal((res.data as { total?: number }).total || res.data.items.length)
        }
      })
      .catch(() => setPeople([]))
      .finally(markLoaded)
  }, [search, offset, limit, markLoaded])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Personas</h1>
        <input
          type="text"
          placeholder="Buscar por nombre..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setOffset(0) }}
          className="w-64 rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
        />
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : people.length === 0 ? (
        <EmptyState
          title="No se encontraron personas"
          description="Ejecuta el seed de la API para generar datos de prueba."
        />
      ) : (
        <>
          <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
            <table className="w-full">
              <thead className="border-b border-gray-200 bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                    Nombre
                  </th>
                  <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 md:table-cell">
                    Email
                  </th>
                  <th className="hidden px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500 sm:table-cell">
                    Genero
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-medium uppercase tracking-wider text-gray-500">
                    Accion
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {people.map((person) => (
                  <tr key={person.id} className="transition-colors hover:bg-gray-50">
                    <td className="px-6 py-4 text-sm font-medium text-gray-900">
                      <div className="flex items-center gap-3">
                        <PersonPhoto image={person.image} name={person.name} />
                        <span>{person.name}</span>
                      </div>
                    </td>
                    <td className="hidden px-6 py-4 text-sm text-gray-500 md:table-cell">
                      {person.email || '-'}
                    </td>
                    <td className="hidden px-6 py-4 text-sm text-gray-500 sm:table-cell">
                      {enumLabel(GENDER_OPTIONS, person.gender)}
                    </td>
                    <td className="px-6 py-4 text-right text-sm">
                      <Link
                        to={`/personas/${person.id}`}
                        className="font-medium text-gray-900 hover:underline"
                      >
                        Ver ficha
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between">
            <p className="text-sm text-gray-500">
              Mostrando {people.length} de {total} resultados
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setOffset(Math.max(0, offset - limit))}
                disabled={offset === 0}
                className="rounded-md border border-gray-300 px-3 py-1.5 text-sm font-medium text-gray-700 disabled:opacity-50"
              >
                Anterior
              </button>
              <button
                onClick={() => setOffset(offset + limit)}
                disabled={offset + limit >= total}
                className="rounded-md border border-gray-300 px-3 py-1.5 text-sm font-medium text-gray-700 disabled:opacity-50"
              >
                Siguiente
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
