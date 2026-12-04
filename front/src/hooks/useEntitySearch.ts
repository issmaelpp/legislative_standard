import { useState, useEffect, useCallback } from 'react'
import api from '@/lib/api'

interface Option {
  value: string
  label: string
}

export function useEntitySearch(entityType: string) {
  const [options, setOptions] = useState<Option[]>([])
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')

  useEffect(() => {
    if (search.length < 1) return

    const timer = setTimeout(() => {
      setLoading(true)
      const endpoint = entityType === 'vote-events' ? 'vote-events' : entityType
      api
        .get<{ items?: Array<{ id: string; name?: string; label?: string; text?: string }> } | Array<{ id: string; name?: string; label?: string; text?: string }>>(`/${endpoint}/`, {
          params: { name: search, limit: 20 }
        })
        .then((res) => {
          const items = Array.isArray(res.data) ? res.data : (res.data.items || [])
          setOptions(
            items.map((item) => ({
              value: item.id,
              label: item.name || item.label || item.text?.substring(0, 40) || item.id,
            }))
          )
        })
        .catch(() => setOptions([]))
        .finally(() => setLoading(false))
    }, 300)

    return () => clearTimeout(timer)
  }, [search, entityType])

  const searchOptions = useCallback((q: string) => {
    setSearch(q)
    if (q.length < 1) setOptions([])
  }, [])

  return { options, loading, searchOptions }
}
