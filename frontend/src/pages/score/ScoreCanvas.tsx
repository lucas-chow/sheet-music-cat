/**
 * The score canvas: the page of music itself.
 *
 * The staff view is the Verovio SVG; the numbered view is the DOM the
 * frontend builds. Both are wrapped in the same sheet so the two notations
 * sit on one page and can be read together.
 */

import { Box, Paper, Typography } from "@mui/material";
import type { ReactNode } from "react";

/** The sheet the notation is printed on. */
export function ScoreCanvas({
  staff,
  numbered,
  children,
}: {
  /** The staff notation, or nothing. */
  staff?: ReactNode;
  /** The numbered notation, or nothing. */
  numbered?: ReactNode;
  /** The lyrics and the annotations, over the notation. */
  children?: ReactNode;
}) {
  return (
    <Box
      sx={{
        position: "relative",
        flexGrow: 1,
        minWidth: 0,
        display: "flex",
        justifyContent: "center",
        alignItems: "flex-start",
        overflowX: "auto",
        p: { xs: 1, sm: 2 },
      }}
    >
      <Paper
        variant="outlined"
        sx={{
          position: "relative",
          p: { xs: 1.5, sm: 3 },
          minWidth: "min(100%, 60rem)",
          backgroundColor: "background.paper",
        }}
      >
        {staff}
        {numbered}
        {children}
      </Paper>
    </Box>
  );
}

/** What the canvas shows when the score has nothing in it. */
export function EmptyCanvas({ message }: { message: string }) {
  return (
    <Box sx={{ py: 6, textAlign: "center" }}>
      <Typography variant="body2" color="text.secondary">
        {message}
      </Typography>
    </Box>
  );
}
