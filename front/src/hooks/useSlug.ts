import { useState, useEffect } from 'react';
import api from '../lib/api';
import { useRequestLoading } from './useRequestLoading';

interface UseSlugResult<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export function useSlug<T>(endpoint: string, slug: string | undefined): UseSlugResult<T> {
  const requestKey = slug ? `${endpoint}:${slug}` : null;
  const { loading, markLoaded } = useRequestLoading(requestKey);
  const [result, setResult] = useState<{ key: string; data: T | null; error: string | null } | null>(null);

  useEffect(() => {
    if (!slug || !requestKey) return;

    let cancelled = false;

    const fetchData = async () => {
      try {
        const response = await api.get<T>(`/${endpoint}/by-slug/${slug}`);
        if (!cancelled) {
          setResult({ key: requestKey, data: response.data, error: null });
        }
      } catch (err: any) {
        if (!cancelled) {
          setResult({
            key: requestKey,
            data: null,
            error: err?.response?.data?.detail || 'Error al cargar los datos',
          });
        }
      } finally {
        if (!cancelled) {
          markLoaded();
        }
      }
    };

    fetchData();

    return () => {
      cancelled = true;
    };
  }, [endpoint, markLoaded, requestKey, slug]);

  const currentResult = result?.key === requestKey ? result : null;
  return {
    data: currentResult?.data ?? null,
    loading,
    error: slug ? currentResult?.error ?? null : 'No slug provided',
  };
}
