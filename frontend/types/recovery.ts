/**
 * Type definitions mirroring the FastAPI backend contract.
 *
 * The `POST /recover` endpoint returns HTTP 200 for both outcomes, with the
 * `success` flag discriminating between a found password and an exhausted
 * search. Validation and server errors arrive as non-2xx responses carrying
 * FastAPI's `{ detail }` payload.
 */

/** Form values collected from the user before a recovery request. */
export interface RecoveryRequest {
  prefix: string;
  startYear: number;
  endYear: number;
}

/** Returned with HTTP 200 when a matching password is found. */
export interface RecoverySuccess {
  success: true;
  password: string;
  /** ISO date string (e.g. "1984-07-15") encoded in the password. */
  date: string;
  attempts: number;
  elapsed_seconds: number;
}

/** Returned with HTTP 200 when no candidate password matches. */
export interface RecoveryFailure {
  success: false;
  message: string;
}

/** Discriminated union of the two possible HTTP 200 payloads. */
export type RecoveryResponse = RecoverySuccess | RecoveryFailure;

/** FastAPI error payload shape for non-2xx responses. */
export interface RecoveryError {
  detail: string;
}

/** Liveness payload from `GET /health`. */
export interface HealthResponse {
  status: string;
}
