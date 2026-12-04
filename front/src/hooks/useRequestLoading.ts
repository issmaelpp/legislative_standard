import { useCallback, useEffect, useRef, useState } from 'react'

export function useRequestLoading(requestKey: string | null) {
  const [completedKey, setCompletedKey] = useState<string | null>(null)
  const currentKey = useRef(requestKey)

  useEffect(() => {
    currentKey.current = requestKey
  }, [requestKey])

  const markLoaded = useCallback(() => {
    if (requestKey !== null && currentKey.current === requestKey) {
      setCompletedKey(requestKey)
    }
  }, [requestKey])

  const markLoading = useCallback(() => {
    setCompletedKey(null)
  }, [])

  return {
    loading: requestKey !== null && completedKey !== requestKey,
    markLoading,
    markLoaded,
  }
}
