/**
 * API layer for the recovery backend.
 *
 * All HTTP access lives here so components stay free of network concerns.
 * The base URL defaults to the local FastAPI server and can be overridden
 * with `NEXT_PUBLIC_API_BASE_URL`.
 */

import axios, { AxiosError } from "axios";


import type {
  HealthResponse,
  RecoveryError,
  RecoveryRequest,
  RecoveryResponse,
} from "@/types/recovery";

const baseURL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

const client = axios.create({ baseURL });

/**
 * Pull a human-readable message out of an Axios error, preferring the
 * backend's `{ detail }` payload and falling back to a generic message.
 */
function toErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<RecoveryError>;
    const detail = axiosError.response?.data?.detail;
    if (typeof detail === "string" && detail.length > 0) {
      return detail;
    }
    if (axiosError.code === "ERR_NETWORK") {
      return "Could not reach the recovery service. Is the backend running on port 8000?";
    }
  }
  return "An unexpected error occurred. Please try again.";
}

/** Verify the backend is reachable. */
export async function healthCheck(): Promise<HealthResponse> {
  const { data } = await client.get<HealthResponse>("/health");
  return data;
}

/**
 * Submit a PDF and search parameters to the recovery endpoint.
 *
 * Resolves with the backend's HTTP 200 payload (success or failure). Rejects
 * with an `Error` carrying a friendly message for validation/server errors.
 */
export async function recoverPassword(
  file: File,
  request: RecoveryRequest,
): Promise<RecoveryResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("prefix", request.prefix);
  formData.append("start_year", String(request.startYear));
  formData.append("end_year", String(request.endYear));

  try {
    const { data } = await client.post<RecoveryResponse>(
      "/recover",
      formData,
    );
    return data;
  } catch (error) {
    throw new Error(toErrorMessage(error));
  }
}
