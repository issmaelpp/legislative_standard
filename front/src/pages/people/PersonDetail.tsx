import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'
import type { Person, Membership } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import PersonPhoto from '@/components/shared/PersonPhoto'
import { GENDER_OPTIONS, CONTACT_TYPE_OPTIONS, ROLE_OPTIONS, enumLabel } from '@/lib/options'
import { useRequestLoading } from '@/hooks/useRequestLoading'

export default function PersonDetail() {
  const { id } = useParams<{ id: string }>()
  const [person, setPerson] = useState<Person | null>(null)
  const [memberships, setMemberships] = useState<Membership[]>([])
  const { loading, markLoaded } = useRequestLoading(id ?? null)

  useEffect(() => {
    if (!id) return
    Promise.all([
      api.get<Person>(`/people/${id}`),
      api.get<{ items?: Membership[] } | Membership[]>('/memberships/', { params: { person_id: id } }),
    ])
      .then(([personRes, memRes]) => {
        setPerson(personRes.data)
        if (Array.isArray(memRes.data)) setMemberships(memRes.data)
        else if (memRes.data.items) setMemberships(memRes.data.items)
      })
      .catch(() => setPerson(null))
      .finally(markLoaded)
  }, [id, markLoaded])

  if (loading) return <LoadingSpinner />

  if (!person) {
    return (
      <div className="space-y-4">
        <Link to="/personas" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Personas</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Persona no encontrada</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to="/personas" className="text-sm text-gray-500 hover:text-gray-900">&larr; Volver a Personas</Link>

      <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
        <PersonPhoto image={person.image} name={person.name} large />
        <div className="space-y-1">
        <h1 className="text-2xl font-bold text-gray-900">
          {person.honorific_prefix && `${person.honorific_prefix} `}
          {person.name}
        </h1>
        {person.sort_name && person.sort_name !== person.name && (
          <p className="text-sm text-gray-500">{person.sort_name}</p>
        )}
        {person.pronouns && (
          <p className="text-sm text-gray-400">({person.pronouns})</p>
        )}
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="space-y-4 rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Datos Personales</h2>
          <dl className="space-y-3">
            <Detail label="Email" value={person.email} />
            <Detail label="Genero" value={enumLabel(GENDER_OPTIONS, person.gender)} />
            <Detail label="Fecha de Nacimiento" value={person.birth_date} />
            <Detail label="Identidad Nacional" value={person.national_identity} />
            <Detail label="Nombre" value={person.given_name} />
            <Detail label="Apellido" value={person.family_name} />
          </dl>
        </div>

        <div className="space-y-4">
          {person.biography && (
            <div className="rounded-lg border border-gray-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-gray-900">Biografia</h2>
              <p className="mt-2 whitespace-pre-line text-sm text-gray-600">{person.biography}</p>
            </div>
          )}

          {person.summary && (
            <div className="rounded-lg border border-gray-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-gray-900">Resumen</h2>
              <p className="mt-2 text-sm text-gray-600">{person.summary}</p>
            </div>
          )}

          {person.contact_details && person.contact_details.length > 0 && (
            <div className="rounded-lg border border-gray-200 bg-white p-6">
              <h2 className="text-lg font-semibold text-gray-900">Contacto</h2>
              <ul className="mt-2 space-y-1">
                {person.contact_details.map((contact, i) => (
                  <li key={i} className="text-sm text-gray-600">
                    {enumLabel(CONTACT_TYPE_OPTIONS, contact.type as string)}: {contact.value as string}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      <div className="rounded-lg border border-gray-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-gray-900">Membresias</h2>
        {memberships.length === 0 ? (
          <p className="mt-2 text-sm text-gray-500">Sin membresias registradas</p>
        ) : (
          <ul className="mt-3 space-y-2">
            {memberships.map((m) => (
              <li key={m.id} className="flex items-center justify-between rounded-md bg-gray-50 px-3 py-2">
                <span className="text-sm text-gray-600">
                  <ResolvedName entityType="organizations" id={m.organization_id} />
                  {m.role ? <span className="text-gray-400"> — {enumLabel(ROLE_OPTIONS, m.role)}</span> : ''}
                  {m.post_id && <span className="text-gray-400"> · <ResolvedName entityType="posts" id={m.post_id} /></span>}
                </span>
                {m.start_date && (
                  <span className="text-xs text-gray-400">
                    {m.start_date}{m.end_date ? ` → ${m.end_date}` : ''}
                  </span>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}

function Detail({ label, value }: { label: string; value?: string | null }) {
  if (!value) return null
  return (
    <div>
      <dt className="text-xs font-medium uppercase text-gray-400">{label}</dt>
      <dd className="mt-0.5 text-sm text-gray-900">{value}</dd>
    </div>
  )
}
