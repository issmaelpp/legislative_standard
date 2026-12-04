import { useState, useEffect } from 'react'
import api from '@/lib/api'
import { useRequestLoading } from './useRequestLoading'

const cache = new Map<string, string>()

export function useResolvedName(entityType: string, id: string | null | undefined) {
  const cacheKey = id ? `${entityType}:${id}` : null
  const initialName = cacheKey ? cache.get(cacheKey) : null
  const requestKey = cacheKey && !initialName ? cacheKey : null
  const { loading, markLoaded } = useRequestLoading(requestKey)
  const [resolved, setResolved] = useState<{ key: string; name: string } | null>(null)

  useEffect(() => {
    if (!cacheKey || !id || !requestKey) return
    const endpoint = entityType === 'vote-events' ? 'vote-events' : entityType
    api
      .get<{ id: string; name?: string; label?: string; text?: string }>(`/${endpoint}/${id}`)
      .then((res) => {
        const resolved = res.data.name || res.data.label || res.data.text?.substring(0, 40) || id
        cache.set(cacheKey, resolved)
        setResolved({ key: cacheKey, name: resolved })
      })
      .catch(() => {
        cache.set(cacheKey, id)
        setResolved({ key: cacheKey, name: id })
      })
      .finally(markLoaded)
  }, [cacheKey, entityType, id, markLoaded, requestKey])

  const name = cacheKey ? cache.get(cacheKey) || (resolved?.key === cacheKey ? resolved.name : null) : null
  return { name: name || id || null, loading }
}
