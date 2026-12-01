import { createTheme } from "@mui/material/styles";

/** The single source of colour, spacing and type tokens (DEV-UI-01). */
export const theme = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#2f4858" },
    secondary: { main: "#8a6d3b" },
    background: { default: "#fbfaf7", paper: "#ffffff" },
  },
  typography: {
    fontFamily: '"Iowan Old Style", "Palatino Linotype", Georgia, serif',
    h1: { fontSize: "2.25rem" },
    h2: { fontSize: "1.75rem" },
  },
  spacing: 8,
});
