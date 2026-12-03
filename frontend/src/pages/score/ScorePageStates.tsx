/**
 * The states the score page is in before the score is there.
 *
 * The page is either loading, or it could not read the score, or the score
 * is not there — each one says so in its own words.
 */

import { Alert, Box, CircularProgress } from "@mui/material";

import { AppShell } from "../../components/AppShell";
import { useI18n } from "../../contexts/I18nContext";

/** The page is loading the score. */
export function ScoreLoading() {
  const { t } = useI18n();
  return (
    <AppShell title={t("app.title")}>
      <Box sx={{ display: "flex", justifyContent: "center", py: 8 }}>
        <CircularProgress aria-label={t("score.loading")} />
      </Box>
    </AppShell>
  );
}

/** The score could not be read. */
export function ScoreError({ message }: { message: string }) {
  const { t } = useI18n();
  return (
    <AppShell title={t("app.title")}>
      <Alert severity="error" sx={{ m: 2 }}>
        {message}
      </Alert>
    </AppShell>
  );
}

/** The score is not there. */
export function ScoreNotFound() {
  const { t } = useI18n();
  return (
    <AppShell title={t("app.title")}>
      <Alert severity="info" sx={{ m: 2 }}>
        {t("score.notFound")}
      </Alert>
    </AppShell>
  );
}
