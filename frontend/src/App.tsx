import { Box, Container, Typography } from "@mui/material";
import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router-dom";

const ScoreLibraryPage = lazy(() =>
  import("./pages/ScoreLibraryPage").then((module) => ({ default: module.ScoreLibraryPage })),
);
const ScorePage = lazy(() =>
  import("./pages/ScorePage").then((module) => ({ default: module.ScorePage })),
);

/** The route table; route-level code is lazy-loaded (DEV-UI-05). */
export function App() {
  return (
    <Box sx={{ minHeight: "100vh" }}>
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Typography variant="h4" component="h1" sx={{ mb: 3 }}>
          Sheet Music Studio
        </Typography>
        <Suspense fallback={<Typography>Loading…</Typography>}>
          <Routes>
            <Route path="/" element={<ScoreLibraryPage />} />
            <Route path="/score/:scoreId" element={<ScorePage />} />
            <Route path="*" element={<Typography>Page not found</Typography>} />
          </Routes>
        </Suspense>
      </Container>
    </Box>
  );
}
