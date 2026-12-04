import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import type { VoteEvent, Vote } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { RESULT_OPTIONS, VOTE_OPTION_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function VoteEventDetail() {
  const { id } = useParams<{ id: string }>()
  const [event, setEvent] = useState<VoteEvent | null>(null)
  const [votes, setVotes] = useState<Vote[]>([])
  const { loading, markLoaded } = useRequestLoading(id ?? null)

  useEffect(() => {
    if (!id) return
    Promise.all([
      api.get<VoteEvent>(`/vote-events/${id}`),
      api.get<{ items?: Vote[] } | Vote[]>(`/vote-events/${id}/votes/`),
    ])
      .then(([eventRes, votesRes]) => {
        setEvent(eventRes.data)
        if (Array.isArray(votesRes.data)) setVotes(votesRes.data)
        else if (votesRes.data.items) setVotes(votesRes.data.items)
      })
      .catch(() => setEvent(null))
      .finally(markLoaded)
  }, [id, markLoaded])

  if (loading) return <LoadingSpinner />

  if (!event) {
    return (
      <div className="space-y-4">
        <Link to="/votaciones" className="text-sm text-gray-500">&larr; Volver</Link>
        <p className="text-gray-500">Evento de votacion no encontrado</p>
      </div>
    )
  }

  const counts = (event.counts || []) as Array<{ option: string; value: number }>

  return (
    <div className="space-y-6">
      <Link to="/votaciones" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Votaciones</Link>

      <div>
        <span className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ${
          event.result === 'pass' ? 'bg-green-100 text-green-700' :
          event.result === 'fail' ? 'bg-red-100 text-red-700' :
          'bg-gray-100 text-gray-600'
        }`}>
          {enumLabel(RESULT_OPTIONS, event.result, 'Pendiente')}
        </span>
        <h1 className="mt-2 text-2xl font-bold text-gray-900">
          {event.identifier ? `Votacion ${event.identifier}` : `Votacion ${event.id}`}
        </h1>
        {event.motion_id && (
          <p className="mt-1 text-sm text-gray-500">
            Mocion: <ResolvedName entityType="motions" id={event.motion_id} />
          </p>
        )}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Conteo</h2>
          {counts.length > 0 ? (
            <div className="mt-3 space-y-2">
              {counts.map((c, i) => (
                <div key={i} className="flex items-center justify-between rounded-md bg-gray-50 px-3 py-2">
                  <span className="text-sm font-medium text-gray-700">{enumLabel(VOTE_OPTION_OPTIONS, c.option)}</span>
                  <span className="text-sm text-gray-900">{c.value}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="mt-2 text-sm text-gray-500">Sin datos de conteo</p>
          )}
        </div>

        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Votos Individuales</h2>
          {votes.length === 0 ? (
            <p className="mt-2 text-sm text-gray-500">Sin votos registrados</p>
          ) : (
            <ul className="mt-3 space-y-2">
              {votes.map((v) => (
                <li key={v.id} className="flex items-center justify-between rounded-md bg-gray-50 px-3 py-2">
                  <span className="text-sm text-gray-600">
                    <ResolvedName entityType="people" id={v.voter_id} fallback="Desconocido" />
                  </span>
                  <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                    v.option === 'yes' ? 'bg-green-100 text-green-700' :
                    v.option === 'no' ? 'bg-red-100 text-red-700' :
                    'bg-gray-100 text-gray-600'
                  }`}>
                    {enumLabel(VOTE_OPTION_OPTIONS, v.option)}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}
