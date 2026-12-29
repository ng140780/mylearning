import { useEffect, useState } from "react";
import { getBackendHealth } from "../services/healthService";
import type { HealthResponse } from "../types/api";

type HealthState =
  | { status: "loading"; data: null; error: null }
  | { status: "connected"; data: HealthResponse; error: null }
  | { status: "error"; data: null; error: string };

export function useBackendHealth(): HealthState {
  const [healthState, setHealthState] = useState<HealthState>({
    status: "loading",
    data: null,
    error: null,
  });

  useEffect(() => {
    let isActive = true;

    getBackendHealth()
      .then((data) => {
        if (isActive)
          setHealthState({ status: "connected", data, error: null });
      })
      .catch((error: unknown) => {
        if (isActive) {
          setHealthState({
            status: "error",
            data: null,
            error: error instanceof Error ? error.message : "Unable to connect",
          });
        }
      });

    return () => {
      isActive = false;
    };
  }, []);

  return healthState;
}
