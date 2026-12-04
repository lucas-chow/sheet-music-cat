// Generated from contracts/backend/openapi.json by tools/gen_schema.mjs.
// Never hand-edit this file (DEV-HELP-04).

export interface AnnotationIn {
  content?: string;
  measure_id: string;
  note_id?: string | null;
  offset_x?: number;
  offset_y?: number;
  style?: Record<string, unknown> | null;
  type?: 'text' | 'highlight' | 'fingering' | 'dynamic' | 'drawing';
}

export interface AnnotationOut {
  content: string;
  id: string;
  measure_id: string;
  note_id: string | null;
  offset_x: number;
  offset_y: number;
  score_id: string;
  style: Record<string, unknown> | null;
  type: 'text' | 'highlight' | 'fingering' | 'dynamic' | 'drawing';
}

export interface Body_import_score_api_v1_scores_import_post {
  file: string;
}

export interface Body_upload_score_api_v1_scores_upload_post {
  file: string;
  notation?: Notation;
}

export interface Body_upload_track_api_v1_scores__score_id__track_post {
  file: string;
}

export interface ExportIn {
  format: 'musicxml' | 'midi' | 'pdf' | 'png';
}

export interface HTTPValidationError {
  detail?: ValidationError[];
}

export interface InstrumentIn {
  instrument: 'alto_sax' | 'guitar' | 'flute' | 'piano';
}

export interface JobOut {
  created_at: string;
  error_detail: string | null;
  id: string;
  progress: number;
  score_id: string | null;
  stage: string | null;
  status: 'QUEUED' | 'RUNNING' | 'DONE' | 'FAILED' | 'CANCELLED';
  updated_at: string;
}

export interface KeyIn {
  fifths: number;
}

export interface LyricOut {
  id: string;
  note_id: string | null;
  position: number;
  text: string;
  verse: number;
}

export interface LyricsIn {
  lines?: Record<string, unknown>[];
}

export interface MusicXmlIn {
  musicxml: string;
}

export interface Notation {

}

export interface NoteIn {
  after_note_id?: string | null;
  alter?: number | null;
  dots?: number | null;
  duration?: number | null;
  measure?: string | null;
  octave?: number | null;
  step?: string | null;
}

export interface NumberedMeasureOut {
  barline: string;
  index: number;
  notes: NumberedNoteOut[];
}

export interface NumberedNoteOut {
  accidental: string | null;
  degree: number;
  dots: number;
  duration: number;
  id: string;
  octave: number;
}

export interface NumberedScoreOut {
  fifths: number;
  measures: NumberedMeasureOut[];
  score_id: string;
  time_signature: string;
}

export interface OcrNoteOut {
  bbox: number[] | null;
  confidence: number | null;
  degree: number;
  duration: number;
  id: string;
  octave: number;
}

export interface OcrResultOut {
  notes: OcrNoteOut[];
  score_id: string;
  warnings?: OcrWarningOut[];
}

export interface OcrWarningOut {
  detail: string;
  kind: string;
  measure?: string | null;
}

export interface Page_ScoreOut_ {
  items: ScoreOut[];
  page: number;
  page_size: number;
  total: number;
}

export interface RangeSuggestionOut {
  current_highest: number;
  current_lowest: number;
  fits: boolean;
  instrument: string;
  semitones: number | null;
}

export interface ScoreDetailOut {
  accidental_preference: string;
  created_at: string;
  id: string;
  instrument: string;
  measure_count: number;
  musicxml: string;
  notation: 'staff' | 'numbered';
  page_count?: number;
  source_filename?: string | null;
  target_key: string | null;
  title: string | null;
  transposition: number;
  updated_at: string;
  view: 'staff' | 'numbered' | 'side_by_side';
}

export interface ScoreOut {
  accidental_preference: string;
  created_at: string;
  id: string;
  instrument: string;
  measure_count: number;
  notation: 'staff' | 'numbered';
  source_filename?: string | null;
  target_key: string | null;
  title: string | null;
  transposition: number;
  updated_at: string;
  view: 'staff' | 'numbered' | 'side_by_side';
}

export interface TitleIn {
  title?: string;
}

export interface TrackOut {
  content_type: string;
  filename: string;
  score_id: string;
  size_bytes: number;
}

export interface ValidationError {
  ctx?: unknown;
  input?: unknown;
  loc: string | number[];
  msg: string;
  type: string;
}

export interface ViewSettingsIn {
  accidental_preference?: 'auto' | 'sharp' | 'flat' | null;
  target_key?: string | null;
  transposition?: number | null;
  view?: 'staff' | 'numbered' | 'side_by_side' | null;
}
