/** The score library: every score that has been imported. */

import {
  Alert,
  Box,
  Button,
  Card,
  CardActionArea,
  CardContent,
  Chip,
  CircularProgress,
  Stack,
  Typography,
} from "@mui/material";
import { useState } from "react";
import { Link as RouterLink } from "react-router-dom";

import { AppShell } from "../../components/AppShell";
import { MusicNoteIcon, UploadIcon } from "../../components/icons";
import { useI18n } from "../../contexts/I18nContext";
import { useScores } from "../../hooks/useScores";
import { uploadScore } from "../../services/api";
import { formatDate } from "../../utils/format";

/** The score library. */
export function ScoreLibraryPage() {
  const { t } = useI18n();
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
      setUploadError(reason instanceof Error ? reason.message : t("library.uploadFailed"));
    } finally {
      setIsUploading(false);
    }
  }

  const scores = data?.items ?? [];

  return (
    <AppShell>
      <Box sx={{ px: { xs: 2, sm: 3 }, py: { xs: 2, sm: 3 } }}>
        <Stack
          direction={{ xs: "column", sm: "row" }}
          spacing={2}
          sx={{ alignItems: { sm: "center" }, mb: 3 }}
        >
          <Box sx={{ flexGrow: 1 }}>
            <Typography variant="h2" component="h1" sx={{ fontWeight: 600 }}>
              {t("library.title")}
            </Typography>
            {!isLoading && scores.length > 0 && (
              <Typography variant="body2" color="text.secondary">
                {t("library.scoreCount", { count: scores.length })}
              </Typography>
            )}
          </Box>

          <Button
            component="label"
            variant="contained"
            disabled={isUploading}
            startIcon={
              isUploading ? (
                <CircularProgress size={16} color="inherit" aria-hidden />
              ) : (
                <UploadIcon />
              )
            }
          >
            {isUploading ? t("library.uploading") : t("library.upload")}
            {/* The browser's own file picker: MUI has none, so the input
                is hidden inside the button (see the DEV-UI-03 override). */}
            <input
              hidden
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={(event) => void onUpload(event.target.files?.[0])}
            />
          </Button>
        </Stack>

        {/* The upload is announced, because the button that starts it is
            disabled while it runs and a disabled button says nothing. */}
        <Box role="status" aria-live="polite" sx={{ position: "absolute", left: -9999 }}>
          {isUploading ? t("library.uploading") : ""}
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}
        {uploadError && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {uploadError}
          </Alert>
        )}

        {isLoading && (
          <Box sx={{ display: "flex", justifyContent: "center", py: 8 }}>
            <CircularProgress aria-label={t("library.loading")} />
          </Box>
        )}

        {!isLoading && scores.length === 0 && (
          <Card variant="outlined">
            <CardContent sx={{ textAlign: "center", py: 6 }}>
              <MusicNoteIcon sx={{ fontSize: 40, color: "text.secondary", mb: 1 }} />
              <Typography variant="h5" component="h3" sx={{ mb: 1 }}>
                {t("library.empty")}
              </Typography>
              <Typography color="text.secondary">{t("library.emptyHint")}</Typography>
            </CardContent>
          </Card>
        )}

        <Box
          sx={{
            display: "grid",
            gap: 2,
            gridTemplateColumns: {
              xs: "1fr",
              sm: "repeat(2, 1fr)",
              lg: "repeat(3, 1fr)",
              xl: "repeat(4, 1fr)",
            },
          }}
        >
          {scores.map((score) => (
            <Card key={score.id} variant="outlined" sx={{ height: "100%" }}>
              <CardActionArea
                component={RouterLink}
                to={`/score/${score.id}`}
                sx={{ height: "100%", alignItems: "flex-start" }}
              >
                <CardContent>
                  <Stack direction="row" spacing={1} sx={{ alignItems: "center", mb: 1 }}>
                    <MusicNoteIcon sx={{ fontSize: 20, color: "primary.main" }} />
                    <Typography
                      variant="subtitle1"
                      component="h3"
                      sx={{ fontWeight: 600, lineHeight: 1.3 }}
                    >
                      {score.title ?? score.id}
                    </Typography>
                  </Stack>
                  <Stack direction="row" sx={{ flexWrap: "wrap", gap: 1 }}>
                    <Chip
                      size="small"
                      variant="outlined"
                      label={
                        score.notation === "staff"
                          ? t("library.notation.staff")
                          : t("library.notation.numbered")
                      }
                    />
                    <Chip
                      size="small"
                      variant="outlined"
                      label={t("library.measures", { count: score.measure_count })}
                    />
                    <Chip
                      size="small"
                      variant="outlined"
                      label={formatDate(score.created_at ?? "")}
                    />
                  </Stack>
                </CardContent>
              </CardActionArea>
            </Card>
          ))}
        </Box>
      </Box>
    </AppShell>
  );
}
