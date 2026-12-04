import { act, renderHook } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { useRequestLoading } from '@/hooks/useRequestLoading'

describe('useRequestLoading', () => {
  it('derives loading from the active request key and ignores stale completions', () => {
    const { result, rerender } = renderHook(
      ({ requestKey }) => useRequestLoading(requestKey),
      { initialProps: { requestKey: 'first' as string | null } }
    )
    const finishFirstRequest = result.current.markLoaded

    expect(result.current.loading).toBe(true)
    act(() => result.current.markLoaded())
    expect(result.current.loading).toBe(false)

    rerender({ requestKey: 'second' })
    expect(result.current.loading).toBe(true)

    act(() => finishFirstRequest())
    expect(result.current.loading).toBe(true)

    act(() => result.current.markLoaded())
    expect(result.current.loading).toBe(false)
  })
})
