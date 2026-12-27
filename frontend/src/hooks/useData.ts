import { useCallback, useEffect, useState } from 'react'

export function useData<T>(load: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const refresh = useCallback(async () => { setLoading(true); setError(''); try { setData(await load()) } catch (e) { setError(e instanceof Error ? e.message : 'Something went wrong') } finally { setLoading(false) } }, deps)
  useEffect(() => { void refresh() }, [refresh])
  return { data, setData, loading, error, refresh }
}

