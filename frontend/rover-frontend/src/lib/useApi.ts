"use client";

import { useCallback, useEffect, useRef, useState } from "react";

export interface UseApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  /** True when the value came from the mock fallback (backend unreachable). */
  isMock: boolean;
  reload: () => void;
}

/**
 * Calls `fetcher()` (a real API call). If it throws, falls back to `mock`
 * so the UI still renders. Re-runs when any value in `deps` changes.
 */
export function useApi<T>(
  fetcher: () => Promise<T>,
  mock: T,
  deps: unknown[] = []
): UseApiState<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isMock, setIsMock] = useState(false);
  const tick = useRef(0);

  const run = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetcher();
      setData(res);
      setIsMock(false);
    } catch (e) {
      // Backend offline -> show mock so the page is usable.
      setData(mock);
      setIsMock(true);
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [run, tick.current]);

  const reload = useCallback(() => {
    tick.current += 1;
    run();
  }, [run]);

  return { data, loading, error, isMock, reload };
}
