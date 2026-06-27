/**
 * Type definitions mirroring the FastAPI backend contract.
 *
 * Recovery is asynchronous: `POST /recover` validates the request and returns
 * a `jobId`, then the client polls `GET /jobs/{jobId}` until the job reaches a
 * terminal `completed` or `failed` state. Validation errors still arrive as
 * non-2xx responses carrying FastAPI's `{ detail }` payload.
 */

/** Form values collected from the user before a recovery request. */
export interface RecoveryRequest {
  prefix: string;
  startYear: number;
  endYear: number;
}

/** Returned by `POST /recover` once a background job is queued or checked. */
export interface JobCreated {
  jobId?: string;
  isEncrypted: boolean;
  message?: string;
}

/** Lifecycle states a recovery job moves through. */
export type JobStatusName = "queued" | "running" | "completed" | "failed";

/**
 * State of a recovery job from `GET /jobs/{jobId}`.
 *
 * Fields are status-dependent and omitted by the backend when unset:
 * progress/attempts/total appear while queued or running, password/date/
 * elapsed on completion, and message on failure.
 */
export interface JobStatus {
  status: JobStatusName;
  progress?: number;
  attempts?: number;
  total?: number;
  password?: string;
  /** ISO date string (e.g. "1984-07-15") encoded in the password. */
  date?: string;
  elapsed?: number;
  message?: string;
}

/** FastAPI error payload shape for non-2xx responses. */
export interface RecoveryError {
  detail: string;
}

/** Liveness payload from `GET /health`. */
export interface HealthResponse {
  status: string;
}
