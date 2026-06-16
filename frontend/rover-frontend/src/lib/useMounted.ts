"use client";

import { useEffect, useState } from "react";

/**
 * Returns true only after the component has mounted on the client.
 * Used to defer rendering of time/random-dependent content so the
 * server-rendered HTML matches the first client render (avoids React
 * hydration mismatch errors #418/#423/#425).
 */
export function useMounted(): boolean {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  return mounted;
}
