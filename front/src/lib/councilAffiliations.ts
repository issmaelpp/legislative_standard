import type { Organization } from '@/types'

export function politicalType(organization?: Organization): string | null {
  if (organization?.classification !== 'party') return null
  const kind = organization.identifiers?.find((entry) => entry.scheme === 'political_entity_type')?.identifier
  if (typeof kind === 'string') return kind
  if (organization.id.includes('bloc')) return 'bloc'
  if (organization.id.includes('alianza') || organization.id.includes('alliance')) return 'alliance'
  return 'party'
}
