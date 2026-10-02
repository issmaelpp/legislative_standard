import { useState, useEffect } from 'react'
import api from '@/lib/api'

const cache = new Map<string, string>()

export function useResolvedName(entityType: string, id: string | null | undefined) {
  const cacheKey = id ? `${entityType}:${id}` : null
  const initialName = cacheKey ? cache.get(cacheKey) : null
  const [name, setName] = useState<string | null>(initialName || null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!cacheKey || !id || cache.get(cacheKey)) return
    setLoading(true)
    const endpoint = entityType === 'vote-events' ? 'vote-events' : entityType
    api
      .get<{ id: string; name?: string; label?: string; text?: string }>(`/${endpoint}/${id}`)
      .then((res) => {
        const resolved = res.data.name || res.data.label || res.data.text?.substring(0, 40) || id
        cache.set(cacheKey, resolved)
        setName(resolved)
      })
      .catch(() => {
        cache.set(cacheKey, id)
        setName(id)
      })
      .finally(() => setLoading(false))
  }, [cacheKey, entityType, id])

  return { name: name || id || null, loading }
}
