/**
 * The one API client.
 *
 * Every backend call goes through this module (DEV-UI-06); no component uses
 * `fetch` directly (DEV-UI-07). The types come from the generated contract
 * (DEV-HELP-05).
 */

import type { Page_ScoreOut_ } from "../api/schema";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

/** An error carrying the backend's status and machine-readable code. */
export class ApiError extends Error {
  readonly status: number;
  readonly detail: string;
  readonly code: string;

  constructor(status: number, detail: string, code: string) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.code = code;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    throw await toApiError(response);
  }
  return (await response.json()) as T;
}

async function toApiError(response: Response): Promise<ApiError> {
  const body = (await response.json().catch(() => null)) as {
    detail?: string;
    code?: string;
  } | null;
  return new ApiError(
    response.status,
    body?.detail ?? response.statusText,
    body?.code ?? "UNKNOWN",
  );
}

/** Check that the backend is up. */
export async function fetchHealth(): Promise<string> {
  const response = await fetch("/healthz");
  if (!response.ok) {
    throw new ApiError(response.status, "The backend is not reachable", "UNKNOWN");
  }
  const body = (await response.json()) as { status: string };
  return body.status;
}

/** Fetch a page of the score library. */
export async function fetchScores(page = 1): Promise<Page_ScoreOut_> {
  return request<Page_ScoreOut_>(`/scores?page=${page}`);
}
