import { useResolvedName } from '@/hooks/useResolvedName'

interface ResolvedNameProps {
  entityType: string
  id: string | null | undefined
  fallback?: string
}

export default function ResolvedName({ entityType, id, fallback }: ResolvedNameProps) {
  const { name, loading } = useResolvedName(entityType, id)

  if (!id) return <span className="text-gray-400">{fallback || '—'}</span>
  if (loading) return <span className="text-gray-300">...</span>

  return <span>{name || fallback || id}</span>
}
