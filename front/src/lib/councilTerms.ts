import type { Membership } from '@/types'

export function councilTerm(member?: Membership) {
  const source = member?.sources?.find((entry) => entry.kind === 'official_council_term')
  const startYear = typeof source?.start_year === 'number' ? source.start_year : undefined
  const endYear = typeof source?.end_year === 'number' ? source.end_year : undefined
  return {
    label: startYear && endYear ? `${startYear}–${endYear}` : undefined,
    sourceUrl: typeof source?.url === 'string' && source.url.startsWith('https://') ? source.url : undefined,
  }
}
