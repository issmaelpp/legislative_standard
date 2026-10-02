import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import { formatDate } from '@/lib/utils'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import {
  ROLE_OPTIONS,
  MOTION_WORKFLOW_STATUS_OPTIONS,
  MOTION_CLASSIFICATION_OPTIONS,
  ATTENDANCE_STATUS_OPTIONS,
  enumLabel,
} from '@/lib/options'
import type { Person, Membership, Motion, Speech } from '@/types'
import type { AttendanceRecord } from '@/types/models'
import { useSlug } from '@/hooks/useSlug'

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/)
  if (parts.length >= 2) {
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
  }
  return name.substring(0, 2).toUpperCase()
}

export default function CouncilMemberDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: person, loading } = useSlug<Person>('people', id)
  const [memberships, setMemberships] = useState<Membership[]>([])
  const [motions, setMotions] = useState<Motion[]>([])
  const [attendance, setAttendance] = useState<AttendanceRecord[]>([])
  const [speeches, setSpeeches] = useState<Speech[]>([])

  useEffect(() => {
    if (!person?.id) return
    Promise.all([
      api.get<{ items?: Membership[] } | Membership[]>('/memberships/', { params: { person_id: person.id } }),
      api.get<{ items?: Motion[] } | Motion[]>('/motions/', { params: { creator_id: person.id } }),
      api.get<{ items?: AttendanceRecord[] } | AttendanceRecord[]>('/attendance/', { params: { person_id: person.id, limit: 50 } }),
      api.get<{ items?: Speech[] } | Speech[]>('/speeches/', { params: { speaker_id: person.id, limit: 5 } }),
    ])
      .then(([memRes, motionsRes, attRes, speechesRes]) => {
        setMemberships(Array.isArray(memRes.data) ? memRes.data : (memRes.data.items || []))
        setMotions(Array.isArray(motionsRes.data) ? motionsRes.data : (motionsRes.data.items || []))
        setAttendance(Array.isArray(attRes.data) ? attRes.data : (attRes.data.items || []))
        setSpeeches(Array.isArray(speechesRes.data) ? speechesRes.data : (speechesRes.data.items || []))
      })
      .catch(() => {})
  }, [person?.id])

  if (loading) return <LoadingSpinner />

  if (!person) {
    return (
      <div className="space-y-4">
        <Link to="/concejales" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Concejales</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Concejal no encontrado</p>
        </div>
      </div>
    )
  }

  const concejoMembership = memberships.find((m) => m.organization_id === 'org-concejo')
  const partyMemberships = memberships.filter((m) => {
    const orgId = m.organization_id
    return orgId !== 'org-concejo' && !orgId.includes('bloc') && !orgId.includes('alianza')
  })
  const allianceMembership = memberships.find((m) => m.organization_id.includes('alianza'))
  const blocMembership = memberships.find((m) => m.organization_id.includes('bloc'))
  const committeeMemberships = memberships.filter((m) => m.organization_id.includes('comision'))

  const presencePercent = attendance.length > 0
    ? Math.round((attendance.filter((a) => a.status === 'present').length / attendance.length) * 100)
    : 0

  return (
    <div className="space-y-6">
      <Link to="/concejales" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Concejales</Link>

      <div className="flex items-center gap-5">
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-gray-200 text-xl font-bold text-gray-600 flex-shrink-0">
          {getInitials(person.name)}
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {person.honorific_prefix && `${person.honorific_prefix} `}
            {person.name}
          </h1>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="space-y-6">
          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Perfil</h2>
            <dl className="mt-3 space-y-3">
              <Detail label="Nombre" value={person.name} />
              <Detail label="Prefijo" value={person.honorific_prefix} />
              <Detail label="Resumen" value={person.summary} />
            </dl>
          </section>

          {concejoMembership && (
            <section className="rounded-lg border border-gray-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-gray-900">Cargo actual</h2>
              <dl className="mt-3 space-y-3">
                {concejoMembership.post_id && (
                  <Detail
                    label="Cargo"
                    value={<ResolvedName entityType="posts" id={concejoMembership.post_id} />}
                  />
                )}
                {concejoMembership.start_date && (
                  <Detail label="Desde" value={formatDate(concejoMembership.start_date)} />
                )}
                {concejoMembership.end_date && (
                  <Detail label="Hasta" value={formatDate(concejoMembership.end_date)} />
                )}
              </dl>
            </section>
          )}

          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Afiliacion politica</h2>
            <dl className="mt-3 space-y-4">
              {partyMemberships.length > 0 && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Partido</dt>
                  <dd className="mt-0.5 space-y-1">
                    {partyMemberships.map((m) => (
                      <span key={m.id} className="block text-sm text-gray-900">
                        <ResolvedName entityType="organizations" id={m.organization_id} />
                      </span>
                    ))}
                  </dd>
                </div>
              )}
              {allianceMembership && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Alianza electoral</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">
                    <ResolvedName entityType="organizations" id={allianceMembership.organization_id} />
                    {allianceMembership.start_date && (
                      <span className="text-gray-400"> ({formatDate(allianceMembership.start_date)}
                        {allianceMembership.end_date ? ` - ${formatDate(allianceMembership.end_date)}` : ''})
                      </span>
                    )}
                  </dd>
                </div>
              )}
              {blocMembership && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Bloque</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">
                    <ResolvedName entityType="organizations" id={blocMembership.organization_id} />
                  </dd>
                </div>
              )}
              {partyMemberships.length === 0 && !allianceMembership && !blocMembership && (
                <p className="text-sm text-gray-500">Sin afiliacion registrada</p>
              )}
            </dl>
          </section>

          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Comisiones</h2>
            {committeeMemberships.length === 0 ? (
              <p className="mt-2 text-sm text-gray-500">Sin comisiones asignadas</p>
            ) : (
              <ul className="mt-3 space-y-2">
                {committeeMemberships.map((m) => (
                  <li key={m.id} className="flex items-center justify-between rounded-md bg-gray-50 px-3 py-2">
                    <span className="text-sm text-gray-900">
                      <ResolvedName entityType="organizations" id={m.organization_id} />
                    </span>
                    {m.role && (
                      <span className="text-xs text-gray-500">{enumLabel(ROLE_OPTIONS, m.role)}</span>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>

        <div className="space-y-6">
          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Proyectos presentados</h2>
            {motions.length === 0 ? (
              <p className="mt-2 text-sm text-gray-500">Sin proyectos presentados</p>
            ) : (
              <div className="mt-3 overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-gray-100">
                      <th className="py-2 pr-3 text-left text-xs font-medium text-gray-400">Identificador</th>
                      <th className="py-2 pr-3 text-left text-xs font-medium text-gray-400">Tipo</th>
                      <th className="py-2 pr-3 text-left text-xs font-medium text-gray-400">Estado</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-50">
                    {motions.map((motion) => (
                      <tr key={motion.id}>
                        <td className="py-2 pr-3 font-mono text-gray-600">{motion.identifier || '-'}</td>
                        <td className="py-2 pr-3 text-gray-500">
                          {enumLabel(MOTION_CLASSIFICATION_OPTIONS, motion.classification)}
                        </td>
                        <td className="py-2 pr-3 text-gray-500">{enumLabel(MOTION_WORKFLOW_STATUS_OPTIONS, motion.workflow_status)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Asistencia</h2>
            <div className="mt-3">
              <div className="flex items-center gap-4">
                <div className="text-3xl font-bold text-gray-900">{presencePercent}%</div>
                <div className="text-sm text-gray-500">
                  {attendance.filter((a) => a.status === 'present').length} presente
                  {ATTENDANCE_STATUS_OPTIONS.filter((o) => o.value !== 'present').map((opt) => {
                    const count = attendance.filter((a) => a.status === opt.value).length
                    return count > 0 ? ` · ${count} ${enumLabel(ATTENDANCE_STATUS_OPTIONS, opt.value).toLowerCase()}` : ''
                  })}
                </div>
              </div>
              <p className="mt-1 text-xs text-gray-400">
                Basado en {attendance.length} registros
              </p>
            </div>
          </section>

          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Ultimas intervenciones</h2>
            {speeches.length === 0 ? (
              <p className="mt-2 text-sm text-gray-500">Sin intervenciones registradas</p>
            ) : (
              <ul className="mt-3 space-y-3">
                {speeches.map((speech) => (
                  <li key={speech.id} className="rounded-md bg-gray-50 px-3 py-2">
                    {speech.event_id && (
                      <p className="text-xs font-medium text-gray-500">
                        <ResolvedName entityType="events" id={speech.event_id} />
                      </p>
                    )}
                    {speech.text && (
                      <p className="mt-1 text-sm text-gray-700 line-clamp-2">
                        {speech.text}
                      </p>
                    )}
                    {speech.date && (
                      <p className="mt-1 text-xs text-gray-400">{formatDate(speech.date)}</p>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      </div>
    </div>
  )
}

function Detail({ label, value }: { label: string; value?: React.ReactNode | string | null }) {
  if (!value && value !== 0) return null
  return (
    <div>
      <dt className="text-xs font-medium uppercase text-gray-400">{label}</dt>
      <dd className="mt-0.5 text-sm text-gray-900">{typeof value === 'string' ? value : value}</dd>
    </div>
  )
}
