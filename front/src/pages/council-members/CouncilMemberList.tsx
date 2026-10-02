import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import type { Person, Membership } from '@/types'

interface CouncilMember {
  person: Person
  postLabel: string
  postId: string | null
  blocId: string | null
}

const PRESIDENTE = 'Presidente'
const VP1 = 'Vice Presidente 1'
const VP2 = 'Vice Presidente 2'

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/)
  if (parts.length >= 2) {
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
  }
  return name.substring(0, 2).toUpperCase()
}

function getBorderClass(postLabel: string): string {
  if (postLabel === PRESIDENTE) return 'border-amber-400 ring-2 ring-amber-200'
  if (postLabel === VP1) return 'border-gray-300 ring-2 ring-gray-200'
  if (postLabel === VP2) return 'border-orange-300 ring-2 ring-orange-200'
  return 'border-gray-200'
}

export default function CouncilMemberList() {
  const [members, setMembers] = useState<CouncilMember[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)

    Promise.all([
      api.get<{ items?: Person[] } | Person[]>('/people/', { params: { limit: 100 } }),
      api.get<{ items?: Membership[] } | Membership[]>('/memberships/', { params: { organization_id: 'org-concejo' } }),
    ])
      .then(([peopleRes, memRes]) => {
        const people = Array.isArray(peopleRes.data) ? peopleRes.data : (peopleRes.data.items || [])
        const memberships = Array.isArray(memRes.data) ? memRes.data : (memRes.data.items || [])

        const concejales = people.filter((p) => p.honorific_prefix === 'Concejal')

        const memberMap = new Map<string, { postLabel: string; postId: string | null; blocId: string | null }>()
        memberships.forEach((m) => {
          const existing = memberMap.get(m.person_id)
          const postLabel = m.post_id
            ? m.post_id.endsWith('presidente') ? PRESIDENTE
            : m.post_id.endsWith('vice-presidente-1') ? VP1
            : m.post_id.endsWith('vice-presidente-2') ? VP2
            : 'Concejal'
            : 'Concejal'

          if (!existing || postLabel !== 'Concejal') {
            memberMap.set(m.person_id, {
              postLabel,
              postId: m.post_id || null,
              blocId: m.on_behalf_of_id || null,
            })
          }
        })

        const result: CouncilMember[] = concejales.map((c) => {
          const info = memberMap.get(c.id)
          return {
            person: c,
            postLabel: info?.postLabel || 'Concejal',
            postId: info?.postId || null,
            blocId: info?.blocId || null,
          }
        })

        const priority: Record<string, number> = { [PRESIDENTE]: 0, [VP1]: 1, [VP2]: 2 }
        result.sort((a, b) => {
          const pa = priority[a.postLabel] ?? 3
          const pb = priority[b.postLabel] ?? 3
          if (pa !== pb) return pa - pb
          return a.person.name.localeCompare(b.person.name)
        })

        setMembers(result)
      })
      .catch(() => setMembers([]))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner />

  if (members.length === 0) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-gray-900">Concejales</h1>
        <EmptyState title="No se encontraron concejales" description="Ejecuta el seed de la API para generar datos de prueba." />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Concejales</h1>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {members.map((member) => (
          <Link
            key={member.person.id}
            to={`/concejales/${member.person.slug || member.person.id}`}
            className={`rounded-lg border bg-white p-5 transition-shadow hover:shadow-md ${getBorderClass(member.postLabel)}`}
          >
            <div className="flex flex-col items-center text-center">
              <div className="mb-3 flex h-16 w-16 items-center justify-center rounded-full bg-gray-200 text-lg font-semibold text-gray-600">
                {getInitials(member.person.name)}
              </div>
              <h3 className="text-sm font-semibold text-gray-900">{member.person.name}</h3>
              <p className={`mt-1 text-xs font-medium ${
                member.postLabel === PRESIDENTE ? 'text-amber-700' :
                member.postLabel === VP1 ? 'text-gray-500' :
                member.postLabel === VP2 ? 'text-orange-600' :
                'text-gray-500'
              }`}>
                {member.postLabel}
              </p>
              {member.blocId && (
                <span className="mt-2 inline-flex rounded-full bg-blue-50 px-2.5 py-0.5 text-xs font-medium text-blue-700">
                  <ResolvedName entityType="organizations" id={member.blocId} />
                </span>
              )}
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
