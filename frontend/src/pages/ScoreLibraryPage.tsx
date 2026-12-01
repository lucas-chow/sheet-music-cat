import { Alert, Paper, Stack, Typography } from "@mui/material";

/** The score library: the list of imported scores. */
export function ScoreLibraryPage() {
  return (
    <Stack spacing={2}>
      <Typography variant="h2" component="h2">
        Score library
      </Typography>
      <Alert severity="info">
        No scores yet. Upload a PDF or an image to recognise a printed score.
      </Alert>
      <Paper variant="outlined" sx={{ p: 3 }}>
        <Typography variant="body2">
          The library lists every imported score with its title, its notation and the date it was
          added.
        </Typography>
      </Paper>
    </Stack>
  );
}
