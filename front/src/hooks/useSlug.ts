import { useState, useEffect } from 'react';
import api from '../lib/api';

interface UseSlugResult<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

export function useSlug<T>(endpoint: string, slug: string | undefined): UseSlugResult<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!slug) {
      setLoading(false);
      setError('No slug provided');
      return;
    }

    let cancelled = false;

    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await api.get<T>(`/${endpoint}/by-slug/${slug}`);
        if (!cancelled) {
          setData(response.data);
        }
      } catch (err: any) {
        if (!cancelled) {
          setError(err?.response?.data?.detail || 'Error al cargar los datos');
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchData();

    return () => {
      cancelled = true;
    };
  }, [endpoint, slug]);

  return { data, loading, error };
}
