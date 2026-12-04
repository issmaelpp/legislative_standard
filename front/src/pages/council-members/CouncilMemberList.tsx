import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import EmptyState from '@/components/shared/EmptyState'
import ResolvedName from '@/components/shared/ResolvedName'
import PersonPhoto from '@/components/shared/PersonPhoto'
import { councilTerm } from '@/lib/councilTerms'
import type { Person, Membership, Organization, Post } from '@/types'
import { useRequestLoading } from '@/hooks/useRequestLoading'

interface CouncilMember {
  person: Person
  postLabel: string
  postId: string | null
  blocId: string | null
  term?: string
}

const PRESIDENTE = 'Presidente'
const VP1 = 'Vice Presidente 1'
const VP2 = 'Vice Presidente 2'

function getBorderClass(postLabel: string): string {
  if (postLabel === PRESIDENTE) return 'border-amber-400 ring-2 ring-amber-200'
  if (postLabel === VP1) return 'border-gray-300 ring-2 ring-gray-200'
  if (postLabel === VP2) return 'border-orange-300 ring-2 ring-orange-200'
  return 'border-gray-200'
}

export default function CouncilMemberList() {
  const [members, setMembers] = useState<CouncilMember[]>([])
  const { loading, markLoaded } = useRequestLoading('council-members')

  useEffect(() => {
    Promise.all([
      api.get<{ items?: Person[] } | Person[]>('/people/', { params: { limit: 100 } }),
      api.get<{ items?: Membership[] } | Membership[]>('/memberships/', { params: { limit: 100 } }),
      api.get<Organization[]>('/organizations/', { params: { limit: 100 } }),
      api.get<Post[]>('/posts/', { params: { limit: 100 } }),
    ])
      .then(([peopleRes, memRes, orgRes, postRes]) => {
        const people = Array.isArray(peopleRes.data) ? peopleRes.data : (peopleRes.data.items || [])
        const memberships = Array.isArray(memRes.data) ? memRes.data : (memRes.data.items || [])

        const councilIds = new Set(orgRes.data.filter((org) => org.classification === 'legislature').map((org) => org.id))
        const councilMemberships = memberships.filter((member) => councilIds.has(member.organization_id))
        const memberIds = new Set(councilMemberships.map((member) => member.person_id))
        const concejales = people.filter((person) => memberIds.has(person.id))
        const posts = new Map(postRes.data.map((post) => [post.id, post]))

        const memberMap = new Map<string, { postLabel: string; postId: string | null; blocId: string | null }>()
        councilMemberships.forEach((m) => {
          const existing = memberMap.get(m.person_id)
          const post = m.post_id ? posts.get(m.post_id) : undefined
          const postLabel = post?.role === 'president' ? PRESIDENTE
            : post?.role === 'vice_president' ? post.label.replace(/º/g, '').replace(/ del Concejo Deliberante/g, '')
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
            term: councilTerm(councilMemberships.find((member) => member.person_id === c.id)).label,
          }
        })

        const priority: Record<string, number> = { [PRESIDENTE]: 0, [VP1]: 1, [VP2]: 2 }
        result.sort((a, b) => {
          const roleOrder = (priority[a.postLabel] ?? 3) - (priority[b.postLabel] ?? 3)
          if (roleOrder !== 0) return roleOrder
          const surnameA = a.person.family_name?.trim() || a.person.name.trim().split(/\s+/).at(-1) || ''
          const surnameB = b.person.family_name?.trim() || b.person.name.trim().split(/\s+/).at(-1) || ''
          return surnameA.localeCompare(surnameB, 'es', { sensitivity: 'base' })
            || a.person.name.localeCompare(b.person.name, 'es', { sensitivity: 'base' })
        })

        setMembers(result)
      })
      .catch(() => setMembers([]))
      .finally(markLoaded)
  }, [markLoaded])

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
              <div className="mb-3">
                <PersonPhoto image={member.person.image} name={member.person.name} large />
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
              {member.term && <p className="mt-2 text-xs text-gray-500">Mandato {member.term}</p>}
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
