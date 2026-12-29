import { useEffect, useState } from "react";

import { getCurrentUser } from "../services/activityService";
import type { CurrentSession } from "../types/activities";

export function useCurrentSession() {
  const [session, setSession] = useState<CurrentSession | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;
    getCurrentUser()
      .then((currentSession) => {
        if (isMounted) setSession(currentSession);
      })
      .catch((requestError: unknown) => {
        if (isMounted) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Could not load the current account.",
          );
        }
      })
      .finally(() => {
        if (isMounted) setIsLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, []);

  return { session, isLoading, error };
}
