/**
 * The one API client.
 *
 * Every backend call goes through this module (DEV-UI-06); no component uses
 * `fetch` directly (DEV-UI-07). The types come from the generated contract
 * (DEV-HELP-05).
 */

import type {
  AnnotationOut,
  LyricOut,
  JobOut,
  NumberedScoreOut,
  OcrResultOut,
  Page_ScoreOut_,
  RangeSuggestionOut,
  ScoreDetailOut,
  ScoreOut,
  TrackOut,
} from "../api/schema";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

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
  if (response.status === 204) {
    return undefined as T;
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

/** Fetch one score with its corrected MusicXML. */
export async function fetchScore(scoreId: string): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}`);
}

/** Fetch one score as numbered notation. */
export async function fetchNumberedScore(scoreId: string): Promise<NumberedScoreOut> {
  return request<NumberedScoreOut>(`/scores/${scoreId}/numbered`);
}

/** Save the corrected MusicXML of a score. */
export async function saveScore(scoreId: string, musicxml: string): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}`, {
    method: "PUT",
    body: JSON.stringify({ musicxml }),
  });
}

/** Save the display settings of a score. */
export async function saveViewSettings(
  scoreId: string,
  settings: { view?: string; transposition?: number; target_key?: string },
): Promise<ScoreOut> {
  return request<ScoreOut>(`/scores/${scoreId}/view`, {
    method: "PUT",
    body: JSON.stringify(settings),
  });
}

/** Transpose a score. */
export async function transposeScore(
  scoreId: string,
  semitones: number,
): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}/transpose`, {
    method: "POST",
    body: JSON.stringify({ transposition: semitones }),
  });
}

/** Move a score into another key. */
export async function changeScoreKey(
  scoreId: string,
  fifths: number,
): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}/key`, {
    method: "POST",
    body: JSON.stringify({ fifths }),
  });
}

/** Set the instrument a score is written for. */
export async function setScoreInstrument(
  scoreId: string,
  instrument: string,
): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}/instrument`, {
    method: "POST",
    body: JSON.stringify({ instrument }),
  });
}

/** The score as it sounds, rather than as it is written. */
export async function fetchSoundingScore(
  scoreId: string,
  instrument: string,
): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(
    `/scores/${scoreId}/sound?instrument=${instrument}`,
  );
}

/** The raw recognition result of a score. */
export async function fetchOcrResult(scoreId: string): Promise<OcrResultOut> {
  return request<OcrResultOut>(`/scores/${scoreId}/ocr`);
}

/** Give a score the name the user wants. */
export async function renameScore(scoreId: string, title: string): Promise<ScoreOut> {
  return request<ScoreOut>(`/scores/${scoreId}/title`, {
    method: "PUT",
    body: JSON.stringify({ title }),
  });
}

/** Where the file a score was uploaded from is served from. */
export function scoreSourceUrl(scoreId: string): string {
  return `${API_BASE_URL}/scores/${scoreId}/source`;
}

/** A key that brings the score into the range of an instrument. */
export async function fetchRangeSuggestion(
  scoreId: string,
  instrument: string,
): Promise<RangeSuggestionOut> {
  return request<RangeSuggestionOut>(
    `/scores/${scoreId}/range-suggestion?instrument=${instrument}`,
  );
}

/** Every annotation of a score. */
export async function fetchAnnotations(scoreId: string): Promise<AnnotationOut[]> {
  return request<AnnotationOut[]>(`/scores/${scoreId}/annotations`);
}

/** Add an annotation. */
export async function addAnnotation(
  scoreId: string,
  annotation: { measure_id: string; note_id?: string; type: string; content: string },
): Promise<AnnotationOut> {
  return request<AnnotationOut>(`/scores/${scoreId}/annotations`, {
    method: "POST",
    body: JSON.stringify(annotation),
  });
}

/** Delete one annotation. */
export async function deleteAnnotation(
  scoreId: string,
  annotationId: string,
): Promise<void> {
  await request<void>(`/scores/${scoreId}/annotations/${annotationId}`, { method: "DELETE" });
}

/** Upload a score and start its recognition. */
export async function uploadScore(file: File): Promise<JobOut> {
  const form = new FormData();
  form.append("file", file);
  const response = await fetch(`${API_BASE_URL}/scores/upload`, { method: "POST", body: form });
  if (!response.ok) {
    throw await toApiError(response);
  }
  return (await response.json()) as JobOut;
}

/** The lyrics of a score. */
export async function fetchLyrics(scoreId: string): Promise<LyricOut[]> {
  return request<LyricOut[]>(`/scores/${scoreId}/lyrics`);
}

/** Replace the lyrics of a score. */
export async function saveLyrics(
  scoreId: string,
  lines: { verse: number; text: string; note_id: string | null; position: number }[],
): Promise<LyricOut[]> {
  return request<LyricOut[]>(`/scores/${scoreId}/lyrics`, {
    method: "PUT",
    body: JSON.stringify({ lines }),
  });
}

/** One export of a score, as bytes. */
export async function fetchScoreExport(scoreId: string, format: string): Promise<ArrayBuffer> {
  const response = await fetch(`${API_BASE_URL}/scores/${scoreId}/export`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ format }),
  });
  if (!response.ok) {
    throw await toApiError(response);
  }
  return response.arrayBuffer();
}

/** Download an export of the score, under the name the browser gives it. */
export async function downloadScoreExport(scoreId: string, format: string): Promise<void> {
  const bytes = await fetchScoreExport(scoreId, format);
  const url = URL.createObjectURL(new Blob([bytes]));
  const link = document.createElement("a");
  link.href = url;
  link.download = `${scoreId}.${format === "musicxml" ? "musicxml" : format}`;
  link.click();
  URL.revokeObjectURL(url);
}

/** Change a note. */
export async function updateNote(
  scoreId: string,
  noteId: string,
  note: { step?: string; alter?: number; octave?: number; duration?: number; dots?: number },
): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}/notes/${noteId}`, {
    method: "PATCH",
    body: JSON.stringify(note),
  });
}

/** Remove a note. */
export async function deleteNote(
  scoreId: string,
  noteId: string,
): Promise<ScoreDetailOut> {
  return request<ScoreDetailOut>(`/scores/${scoreId}/notes/${noteId}`, { method: "DELETE" });
}

/** The progress of a recognition run. */
export async function fetchJob(jobId: string): Promise<JobOut> {
  return request<JobOut>(`/jobs/${jobId}`);
}

/** The background track of a score. */
export async function fetchTrack(scoreId: string): Promise<TrackOut> {
  return request<TrackOut>(`/scores/${scoreId}/track`);
}

/** The URL the background track of a score is streamed from. */
export function trackAudioUrl(scoreId: string): string {
  return `${API_BASE_URL}/scores/${scoreId}/track/audio`;
}

/** Upload the background track of a score. */
export async function uploadTrack(scoreId: string, file: File): Promise<TrackOut> {
  const form = new FormData();
  form.append("file", file);
  const response = await fetch(`${API_BASE_URL}/scores/${scoreId}/track`, {
    method: "POST",
    body: form,
  });
  if (!response.ok) {
    throw await toApiError(response);
  }
  return (await response.json()) as TrackOut;
}

/** Remove the background track of a score. */
export async function deleteTrack(scoreId: string): Promise<void> {
  await request<void>(`/scores/${scoreId}/track`, { method: "DELETE" });
}
