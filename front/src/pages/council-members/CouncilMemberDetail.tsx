import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import { formatDate } from '@/lib/utils'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import PersonPhoto from '@/components/shared/PersonPhoto'
import {
  ROLE_OPTIONS,
  MOTION_WORKFLOW_STATUS_OPTIONS,
  MOTION_CLASSIFICATION_OPTIONS,
  ATTENDANCE_STATUS_OPTIONS,
  enumLabel,
} from '@/lib/options'
import type { Person, Membership, Motion, Speech, Organization } from '@/types'
import { politicalType } from '@/lib/councilAffiliations'
import { councilTerm } from '@/lib/councilTerms'
import type { AttendanceRecord } from '@/types/models'
import { useSlug } from '@/hooks/useSlug'

export default function CouncilMemberDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: person, loading } = useSlug<Person>('people', id)
  const [memberships, setMemberships] = useState<Membership[]>([])
  const [motions, setMotions] = useState<Motion[]>([])
  const [attendance, setAttendance] = useState<AttendanceRecord[]>([])
  const [speeches, setSpeeches] = useState<Speech[]>([])
  const [organizations, setOrganizations] = useState<Organization[]>([])

  useEffect(() => {
    if (!person?.id) return
    Promise.all([
      api.get<{ items?: Membership[] } | Membership[]>('/memberships/', { params: { person_id: person.id } }),
      api.get<{ items?: Motion[] } | Motion[]>('/motions/', { params: { creator_id: person.id } }),
      api.get<{ items?: AttendanceRecord[] } | AttendanceRecord[]>('/attendance/', { params: { person_id: person.id, limit: 50 } }),
      api.get<{ items?: Speech[] } | Speech[]>('/speeches/', { params: { speaker_id: person.id, limit: 5 } }),
      api.get<Organization[]>('/organizations/', { params: { limit: 100 } }),
    ])
      .then(([memRes, motionsRes, attRes, speechesRes, orgRes]) => {
        setMemberships(Array.isArray(memRes.data) ? memRes.data : (memRes.data.items || []))
        setMotions(Array.isArray(motionsRes.data) ? motionsRes.data : (motionsRes.data.items || []))
        setAttendance(Array.isArray(attRes.data) ? attRes.data : (attRes.data.items || []))
        setSpeeches(Array.isArray(speechesRes.data) ? speechesRes.data : (speechesRes.data.items || []))
        setOrganizations(orgRes.data)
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

  const organizationMap = new Map(organizations.map((organization) => [organization.id, organization]))
  const concejoMembership = memberships.find((member) => organizationMap.get(member.organization_id)?.classification === 'legislature')
  const term = councilTerm(concejoMembership)
  const politicalMemberships = memberships.filter((member) => politicalType(organizationMap.get(member.organization_id)) !== null)
  const committeeMemberships = memberships.filter((member) => organizationMap.get(member.organization_id)?.classification === 'committee')

  const presencePercent = attendance.length > 0
    ? Math.round((attendance.filter((a) => a.status === 'present').length / attendance.length) * 100)
    : 0

  return (
    <div className="space-y-6">
      <Link to="/concejales" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Concejales</Link>

      <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
        <PersonPhoto image={person.image} name={person.name} large />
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
              <Detail label="Título o profesión" value={person.honorific_prefix || 'Título sin confirmar'} />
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
              </dl>
              <h3 className="mt-5 text-sm font-semibold text-gray-900">Mandato en la banca</h3>
              <dl className="mt-3 space-y-3">
                <Detail label="Período" value={term.label || 'Sin período informado'} />
              </dl>
              {term.sourceUrl && (
                <a href={term.sourceUrl} target="_blank" rel="noopener noreferrer"
                  className="mt-3 inline-block text-xs text-blue-700 hover:underline">
                  Fuente: Gobierno de Corrientes
                </a>
              )}
            </section>
          )}

          <section className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Afiliacion politica</h2>
            <dl className="mt-3 space-y-4">
              {[
                ['party', 'Partido'], ['bloc', 'Bloque'],
                ['alliance', 'Alianza electoral'], ['association', 'Identificación adicional'],
              ].map(([kind, label]) => {
                const entries = politicalMemberships.filter((member) => politicalType(organizationMap.get(member.organization_id)) === kind)
                return entries.length > 0 ? (
                  <div key={kind}>
                    <dt className="text-xs font-medium uppercase text-gray-400">{label}</dt>
                    <dd className="mt-0.5 space-y-1">
                      {entries.map((member) => (
                        <span key={member.id} className="block text-sm text-gray-900">
                          {kind === 'association' ? member.label : organizationMap.get(member.organization_id)?.name}
                        </span>
                      ))}
                    </dd>
                  </div>
                ) : null
              })}
              {politicalMemberships.length === 0 && (
                <p className="text-sm text-gray-500">Sin afiliación registrada</p>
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
