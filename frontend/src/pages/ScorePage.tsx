/** One score: the staff view, the numbered view, and the switch between them. */

import { Alert, Box, CircularProgress, Paper, Stack, Typography } from "@mui/material";
import { useState } from "react";
import { useParams } from "react-router-dom";

import { NumberedView } from "../components/NumberedView";
import type { ScoreView } from "../components/ViewSwitch";
import { ViewSwitch } from "../components/ViewSwitch";
import { useStaffView } from "../components/useStaffView";
import { useScore } from "../hooks/useScores";

/** The score page. */
export function ScorePage() {
  const { scoreId } = useParams();
  const { data, isLoading, error } = useScore(scoreId);
  const [view, setView] = useState<ScoreView>("staff");
  const staff = useStaffView(data?.score.musicxml ?? null);

  if (isLoading) {
    return <CircularProgress />;
  }
  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }
  if (!data) {
    return <Alert severity="info">The score could not be opened.</Alert>;
  }

  const showStaff = view === "staff" || view === "side_by_side";
  const showNumbered = view === "numbered" || view === "side_by_side";

  return (
    <Stack spacing={2}>
      <Stack direction="row" spacing={2} sx={{ alignItems: "center" }}>
        <Typography variant="h2" component="h2" sx={{ flexGrow: 1 }}>
          {data.score.title ?? data.score.id}
        </Typography>
        <ViewSwitch view={view} onChange={setView} />
      </Stack>

      {staff.error && <Alert severity="warning">{staff.error}</Alert>}

      <Stack direction={view === "side_by_side" ? "row" : "column"} spacing={2}>
        {showStaff && (
          <Paper variant="outlined" sx={{ p: 2, flexGrow: 1, overflowX: "auto" }}>
            {staff.svg ? (
              <Box
                className="staff-view"
                data-testid="staff-view"
                sx={{ "& svg": { width: "100%", height: "auto" } }}
                dangerouslySetInnerHTML={{ __html: staff.svg }}
              />
            ) : (
              <Typography variant="body2">The score is empty.</Typography>
            )}
          </Paper>
        )}
        {showNumbered && data.numbered && (
          <Paper variant="outlined" sx={{ p: 2, flexGrow: 1 }}>
            <NumberedView score={data.numbered} />
          </Paper>
        )}
      </Stack>
    </Stack>
  );
}
