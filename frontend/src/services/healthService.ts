import type { HealthResponse } from "../types/api";
import { getJson } from "./apiClient";

export function getBackendHealth(): Promise<HealthResponse> {
  return getJson<HealthResponse>("/api/health/");
}
