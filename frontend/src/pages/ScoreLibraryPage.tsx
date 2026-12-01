/** The score library: every score that has been imported. */

import { Alert, Button, CircularProgress, Paper, Stack, Typography } from "@mui/material";
import { useState } from "react";
import { Link as RouterLink } from "react-router-dom";

import { useScores } from "../hooks/useScores";
import { uploadScore } from "../services/api";
import { formatDate } from "../utils/format";

/** The score library. */
export function ScoreLibraryPage() {
  const { data, isLoading, error, reload } = useScores();
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  async function onUpload(file: File | undefined) {
    if (!file) {
      return;
    }
    setIsUploading(true);
    setUploadError(null);
    try {
      await uploadScore(file);
      reload();
    } catch (reason) {
      setUploadError(reason instanceof Error ? reason.message : String(reason));
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <Stack spacing={2}>
      <Stack direction="row" spacing={2} sx={{ alignItems: "center" }}>
        <Typography variant="h2" component="h2" sx={{ flexGrow: 1 }}>
          Score library
        </Typography>
        <Button component="label" variant="contained" disabled={isUploading}>
          {isUploading ? "Uploading…" : "Upload a score"}
          <input
            hidden
            type="file"
            accept=".pdf,.png,.jpg,.jpeg"
            onChange={(event) => void onUpload(event.target.files?.[0])}
          />
        </Button>
      </Stack>

      {error && <Alert severity="error">{error}</Alert>}
      {uploadError && <Alert severity="error">{uploadError}</Alert>}
      {isLoading && <CircularProgress />}

      {!isLoading && data && data.items && data.items.length === 0 && (
        <Alert severity="info">
          No scores yet. Upload a PDF or an image to recognise a printed score.
        </Alert>
      )}

      {data?.items?.map((score) => (
        <Paper key={score.id} variant="outlined" sx={{ p: 2 }}>
          <Stack direction="row" spacing={2} sx={{ alignItems: "center" }}>
            <Typography sx={{ flexGrow: 1 }}>
              <RouterLink to={`/score/${score.id}`}>{score.title ?? score.id}</RouterLink>
            </Typography>
            <Typography variant="body2">{score.notation === "staff" ? "Staff" : "Numbered"}</Typography>
            <Typography variant="body2">{formatDate(score.created_at ?? "")}</Typography>
          </Stack>
        </Paper>
      ))}
    </Stack>
  );
}
