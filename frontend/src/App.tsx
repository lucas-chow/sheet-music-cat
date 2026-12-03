import { Box, CircularProgress } from "@mui/material";
import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router-dom";

import { useI18n } from "./contexts/I18nContext";

const ScoreLibraryPage = lazy(() =>
  import("./pages/library/ScoreLibraryPage").then((module) => ({ default: module.ScoreLibraryPage })),
);
const ScorePage = lazy(() =>
  import("./pages/score/ScorePage").then((module) => ({ default: module.ScorePage })),
);

/** The route table; route-level code is lazy-loaded (DEV-UI-05). */
export function App() {
  const { t } = useI18n();

  return (
    <Suspense
      fallback={
        <Box sx={{ display: "flex", justifyContent: "center", py: 8 }}>
          <CircularProgress aria-label={t("app.loading")} />
        </Box>
      }
    >
      <Routes>
        <Route path="/" element={<ScoreLibraryPage />} />
        <Route path="/score/:scoreId" element={<ScorePage />} />
        <Route path="*" element={<Box sx={{ p: 4 }}>Page not found</Box>} />
      </Routes>
    </Suspense>
  );
}
